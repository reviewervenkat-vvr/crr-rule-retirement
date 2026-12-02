"""Summarise results_census_mix*/extra_*.json (Supplement S19). Usage: python -X utf8 summ_mix.py [folder]"""
import summarize
summarize.NAME.update({"modeM": "Mixture 1/(s(s+1))", "modeMs": "Mixture 1/(s ln^2(s+1))",
                       "modeB_noR": "Mode B-F, no restarts", "modeM_noR": "Mixture 1/(s(s+1)), no restarts",
                       "modeMs_noR": "Mixture 1/(s ln^2(s+1)), no restarts",
                       "modeBR2000": "Mode B-R, n = 2,000", "modeBR5000": "Mode B-R, n = 5,000"})
import summ_extra
summ_extra.NAME = summarize.NAME
if __name__ == "__main__":
    summ_extra.main()
