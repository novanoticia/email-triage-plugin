cd ../wt-mut
for V in venv venv39; do echo "== $V $(git rev-parse --short HEAD)"; ( time env EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../$V/bin/python -m unittest discover -s tests -t . 2>&1 | tail -4 ) 2>&1; done > ../E/suite_ronda2.txt
env EMAIL_TRIAGE_HOME="$(mktemp -d)" PYTHONDONTWRITEBYTECODE=1 ../venv/bin/python scripts/i18n_validar.py >> ../E/suite_ronda2.txt 2>&1; echo "i18n $?" >> ../E/suite_ronda2.txt
