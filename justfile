# Run all verification gates. Single source: CI (.github/workflows/pytest.yml) runs `just check`.
check:
    python -m pytest samasacakra/top1000/tests -q
    python scripts/eval_sandhi_split.py
    python samasacakra/check_quiz.py
    python samasacakra/check_frequency.py
    python samasacakra/check_frequency.py --selftest
    python samasacakra/top1000/check_top1000.py
    python samasacakra/top1000/check_rules.py
    python klammerdiagramm/check_historical_plate.py
    node scripts/build_drumam.mjs --check
    node drumam/tests/clickthrough.test.mjs
    node drumam/tests/trainer.test.mjs
    python scripts/check_route_pilot.py
    python samasacakra/top1000/check_scharf_receipt.py

mw-cache mw_dir="../MWderivations":
    python scripts/build_mw_cache.py --mw-dir {{mw_dir}}

mine-candidates mw_dir="../MWderivations":
    python scripts/mine_trainer_candidates.py --compounds {{mw_dir}}/compounds/compounds.txt --reverse-classified {{mw_dir}}/issue15/compounds_reverse_classified.tsv --both-sides {{mw_dir}}/issue15/compounds_both_sides.tsv --exclude-taddhita --contrast-pairs --typed-only --min-types 2
