# Studio system map

Generated capability table: `python3 pipeline/tools/system_map.py`  
Machine-readable source: `pipeline/rules/capabilities.yaml`

## What each layer is

```text
Claude / ChatGPT / Room task -------> external website or editor
        |                                      |
        | typed artifact                       | manual import (often missing today)
        v                                      v
Studio app (the primary harness) <--- project files / takes.csv
        |
        | resolves project state + knowledge + approvals + cost
        v
Shared boundary modules
  knowledge_gate.py  provenance and required-source checks
  lgc.py             project/group/shot resolution and CLI workflows
  videogen.py        provider payload, reservation, submission and evidence
  edit_engine.py     deterministic rendering
        |
        v
Provider or local executor -> job/take/render evidence -> review -> learning proposal
```

Studio is the primary harness because it coordinates project state, approvals, costs and executors. It is not yet the only harness: Claude chats, Dreamina in Chrome, ChatGPT generation and external editors can bypass Studio. A skill is an authored procedure; an agent is a possible worker; the KB supplies knowledge.

The registry is the canonical inventory of workflow contracts. `SYSTEM-MAP.md` is its generated human view; they are related, not the same artifact.

## Capability registry

| Capability | Status | Phase | Unit | Owner | Knowledge pack | Approval | Runner | Known bypass |
|---|---|---|---|---|---|---|---|---|
| set_project_intent | partial | develop | project | producer | project_intent | grace | studio_intent_form, capability_task | intent_decisions_live_in_chat |
| develop_source | implemented | develop | project | showrunner | source_development | grace | studio_capability_task | manual_import_is_explicit_fallback |
| review_story | partial | develop | project | showrunner | story_review | grace_resolves_open_questions | lgc_storycheck, capability_task | review_stays_in_chat |
| design_structure | implemented | plan | episode | showrunner | script_development | grace | studio_capability_task | manual_import_is_explicit_fallback |
| build_bibles | implemented | plan | project | production_designer | visual_development | grace | studio_capability_task, studio_bible_review | manual_import_is_explicit_fallback |
| plan_shots | implemented | plan | episode | cinematographer, script_supervisor | shot_planning | grace | studio_capability_task | manual_import_is_explicit_fallback |
| validate_blocking | implemented | plan | shot_or_group | script_supervisor | blocking_review | fix_or_waive | lgc_blocking | manual_flags_ok |
| plan_fight | partial | plan | sequence | showrunner, cinematographer | fight_planning | grace | lgc_beatmap, capability_task | fight_map_written_in_chat |
| generate_stills | implemented | make | still_batch | production_designer | stills_job | cost_confirmation | stills_codex_py, stillsjob_py, images_py | free_form_chatgpt_generation |
| generate_video | implemented | make | group_or_shot | seedance_engineer | group_prompt | cost_window | videogen_py, lgc_video, lgc_group | provider_website |
| review_video | implemented | make | take | script_supervisor, cinematographer | video_review | grace_keeps_or_rejects | studio_specialist_review, studio_review | grace_may_still_review_directly |
| demand_study | implemented | develop | study | research_strategist | demand_research | grace_approves_paid_collection | demand_workspace, demand_anthropic | off_topic_or_incomplete_sample |
| import_collector_snapshots | proposed | develop | post | research_strategist | demand_research | none_free_import | studio_importer | external_snapshots_retain_creator_identity |
| update_idea_slate | partial | develop | idea | creative_director | idea_evaluation | grace_greenlight | pipeline_ideas_yaml, external_idea_slate_skill | stores_can_drift |
| import_script_spec | proposed | plan | episode | showrunner | script_development | grace_g3_lock | studio_importer | prose_is_copied_between_chats |
| import_storyboard | proposed | plan | episode | cinematographer, script_supervisor | storyboard_planning | grace_previews_diff | studio_importer | external_one_action_per_clip_can_override_group_strategy |
| write_group_prompt | implemented | make | group | seedance_engineer | seedance: group_prompt; seedance_fight: group_prompt_fight; eigen: eigen_prompt | cost_window_or_browser_import | studio_seat_task | legacy_projects_may_retain_external_prompts |
| direct_group_prompt | implemented | make | group | creative_director | prompt_direction | grace | studio_seat_task | seedance_engineer_infers_creative_direction |
| import_browser_take | proposed | make | group_or_shot | producer | external_take_receipt | recorded_grace_spend_approval | studio_importer | browser_generation_not_imported |
| still_review | implemented | make | still | script_supervisor | still_review | keep_required | stillscheck_py | approval_in_external_chat |
| make_stills_chatgpt | partial | make | still_batch | production_designer | stills_job | grace_confirms_count_and_cost | stills_codex_py, stillsjob_py, paste_route | free_form_chatgpt_generation |
| write_edit_plan | partial | finish | take | editor | edit_planning | grace_in_edit_plan | claude_chat, edit_plan_py | plan_can_be_authored_outside_studio |
| render_edit | implemented | finish | cut | editor | edit_planning | grace_in_edit_plan | lgc_render, montage_py, studio_cut_compile, autoedit_preview | capcut, chat_run_finish_pass |
| edit_review | implemented | finish | cut | editor | edit_review | grace_keeps_or_undoes | edit_review_py | external_finishing_after_review |
| finish_and_release | implemented | release | cut | editor, copywriter | release | grace | studio_seat_task, studio_release | external_post_is_unrecorded_until_imported |
| study_craft_reference | external | learn | reference_batch | creative_director | craft_reference_study | grace_for_canonical_rule_changes | claude_chrome_skill | skill_currently_writes_kb_directly |
| promote_learning | implemented | learn | rule | asset_librarian | learning_proposal | grace | studio_seat_task, studio_proposal | canonical_promotion_requires_separate_approval |

## Crossings and their actual coverage

### Group or shot prompt

```text
authored prompt or Markdown prompt_source
  -> [Studio/CLI path only] resolves identity/look/continuity/sound
  -> self-attested sources_read + before-sending + resolved hash
  -> reference approval
  -> cost estimate token
  -> same checks again at submission
  -> provider
```

Dreamina-in-Chrome currently bypasses this entire crossing and is logged later by hand. The attestation proves that required names were supplied; it does not prove that the files were freshly read or injected. The target is a model-specific pack captured at save or browser-take import.

### Edit render

```text
edit specification
  -> provenance.edit_plan
  -> explicit Sources read section
  -> Editor card's required sources
  -> Approved by Grace line
  -> Studio Compile / lgc render / montage / auto-edit preview
  -> shared edit engine
```

## Highest-risk gaps

- Browser generation can spend and produce a take with no cost token, knowledge gate or job record.
- Prompt provenance is self-attested and Seedance-specific; packs must branch by model and be captured rather than remembered.
- Claude-side skills can write canonical KB, lessons and cards without a promotion approval.
- Formal demand, slate, script and storyboard skills are external and registered, but their import adapters are not built.
- External edit finishing and release have no canonical release record.

## Target Studio-native lifecycle

```text
Demand -> Idea -> Script -> Storyboard -> Group plan
  -> Prompt -> Stills -> Video -> Edit -> Review -> Release -> Learn

At every stage:
assign task -> inject tools + knowledge -> produce artifact
  -> validate/approve -> log result -> advance NEXT
```

Claude, ChatGPT, Dreamina, Seedance and local scripts are executors behind Studio. External import is a compatibility fallback, not the intended production workflow.
