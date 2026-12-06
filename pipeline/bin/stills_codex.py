"""Run the existing stills job in a separate Codex workspace."""

import fcntl
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

from PIL import Image


CODEX_APP = "/Applications/ChatGPT.app/Contents/Resources/codex-cli/CodexCLI.app/Contents/MacOS/codex"


def signed_in(env):
    """Use the ChatGPT account already signed into Codex."""
    command = shutil.which("codex", path=env.get("PATH"))
    if not command and os.access(CODEX_APP, os.X_OK):
        command = CODEX_APP
    if not command:
        return None, "Codex is unavailable. You can copy the ChatGPT line instead."
    try:
        status = subprocess.run([command, "login", "status"], env=env,
                                capture_output=True, text=True, timeout=8)
    except (OSError, subprocess.TimeoutExpired):
        return None, "Studio could not verify the Codex sign-in. You can copy the ChatGPT line instead."
    if status.returncode or "logged in using chatgpt" not in (status.stdout + status.stderr).lower():
        return None, "Sign in to Codex with ChatGPT, or copy the ChatGPT line instead."
    return command, ""


def reserve(project):
    handle = (Path(project) / ".stills-codex.lock").open("a")
    try:
        fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except BlockingIOError:
        handle.close()
        return None
    return handle


def run(command, env, job, publish, *, timeout=1800, reservation=None):
    """Publish only readable PNGs with expected names. Keep valid output from a partial run."""
    keys = job["included"]
    expected = {key + ".png" for key in keys}
    with tempfile.TemporaryDirectory(prefix="studio-codex-stills-") as temp:
        root = Path(temp).resolve()
        text = Path(job["local"]).read_text(encoding="utf-8")
        rewritten, scheduled = [], set()
        for line in text.splitlines():
            if line.startswith("Output path: "):
                name = Path(line.removeprefix("Output path: ")).name
                if name not in expected or name in scheduled:
                    raise ValueError("Studio could not match the requested stills to the job file.")
                scheduled.add(name)
                line = f"Output path: {root / name}"
            rewritten.append(line)
        if scheduled != expected:
            raise ValueError("Studio could not find every requested still in the job file.")
        path = root / "job.md"
        path.write_text("\n".join(rewritten) + "\n", encoding="utf-8")
        args = [command, "-a", "never", "exec", "--ignore-user-config", "--ignore-rules", "--ephemeral",
                "--skip-git-repo-check", "--sandbox", "workspace-write", "--cd", str(root),
                "--enable", "image_generation", "-c", 'model_provider="openai"', "-c", 'forced_login_method="chatgpt"',
                "-c", "sandbox_workspace_write.exclude_tmpdir_env_var=true",
                "-c", "sandbox_workspace_write.exclude_slash_tmp=true",
                "Read job.md and use Codex's built-in image generation for each still. Use all specified reference "
                "images. Save each result under its specified output filename. Keep all project files untouched."]
        try:
            result = subprocess.run(args, env=env, cwd=root, stdin=subprocess.DEVNULL,
                                    capture_output=True, text=True, errors="replace", timeout=timeout,
                                    pass_fds=(reservation.fileno(),) if reservation else ())
            output = (result.stdout + " " + result.stderr).lower()
            limited = any(term in output for term in ("usage limit", "rate_limit", "rate limit", "usage_limit"))
            notice = "Codex reached a usage limit." if limited else ""
            if result.returncode and not notice:
                notice = "Codex stopped before it confirmed completion."
        except subprocess.TimeoutExpired:
            notice = "Codex ran out of time."
        except OSError:
            notice = "Studio could not start Codex."

        made = []
        for key in keys:
            image = root / (key + ".png")
            if image.is_symlink() or not image.is_file():
                continue
            try:
                with Image.open(image, formats=["PNG"]) as candidate:
                    candidate.verify()
            except (OSError, Image.DecompressionBombError, SyntaxError):
                continue
            if publish(key, image):
                made.append(key)
    return made, notice
