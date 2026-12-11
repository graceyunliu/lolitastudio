# Studio production gate reads

These declarations mirror the source requirements from the Claude production gate table that apply to Studio tasks. The Claude-hosted skill itself lives outside this repository. Keep both in sync when a gate changes. Seat cards declare their step-specific reads using the same syntax. Add `when=module` or `when=key=value` for conditional requirements.

| Gate | Studio pack | Required craft inputs |
|---|---|---|
| Structure | Story review and script development | Structure, emotion vocabulary |
| Plan shots and storyboard | Shot and storyboard planning | Composition, move index and relevant cards. Fight rhythm and action principles on fight projects |
| Write video prompt | Seedance group prompt packs | Prompting guide, move index and relevant cards. Fight formats and matched examples on the fight route |
| Plan and review the edit | Edit planning and review | Editing guidance, emotion vocabulary. Fight rhythm on fight projects |

<!-- pack-read story_review,script_development kb/story/structure.md -->
<!-- pack-read story_review,script_development kb/story/emotions.md -->
<!-- pack-read shot_planning,storyboard_planning kb/craft/composition.md -->
<!-- pack-read shot_planning,storyboard_planning kb/craft/techniques.yaml -->
<!-- pack-read shot_planning,storyboard_planning kb/craft/fight-rhythm.md when=fight -->
<!-- pack-read shot_planning,storyboard_planning kb/craft/action-principles.md when=fight -->
<!-- pack-read group_prompt,group_prompt_fight kb/craft/seedance-prompting.md when=video_model=seedance -->
<!-- pack-read group_prompt,group_prompt_fight kb/craft/techniques.yaml -->
<!-- pack-read group_prompt_fight kb/craft/fight-prompts.md -->
<!-- pack-read group_prompt_fight kb/craft/sources/fight-refs/fight-prompts-library.md -->
<!-- pack-read edit_planning,edit_review kb/craft/editing.md -->
<!-- pack-read edit_planning,edit_review kb/story/emotions.md -->
<!-- pack-read edit_planning,edit_review kb/craft/fight-rhythm.md when=fight -->
