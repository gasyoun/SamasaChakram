# Run all verification gates. Single source: scripts/run_all_checks.py -
# CI (.github/workflows/pytest.yml) runs the same script, so local and CI
# execute one gate list and cannot drift (retro 15-12-2026, candidate 1).
check:
    python scripts/run_all_checks.py

mw-cache mw_dir="../MWderivations":
    python scripts/build_mw_cache.py --mw-dir {{mw_dir}}

mine-candidates mw_dir="../MWderivations":
    python scripts/mine_trainer_candidates.py --compounds {{mw_dir}}/compounds/compounds.txt --reverse-classified {{mw_dir}}/issue15/compounds_reverse_classified.tsv --both-sides {{mw_dir}}/issue15/compounds_both_sides.tsv --exclude-taddhita --contrast-pairs --typed-only --min-types 2
