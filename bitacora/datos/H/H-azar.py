import random, sys, yaml
S="plugins/email-triage/skills/email-triage"; sys.path.insert(0,S+"/scripts")
import triage_helpers as th
random.seed(203); base=yaml.safe_load(open(S+"/config.yaml",encoding="utf-8")); C=base["criterios_epistemicos"]
arch=mal=0
for i in range(20000):
    cfg=dict(base,filtros=dict(base["filtros"],suelo_prioritarios=random.choice([None,"READING_LATER","REVIEW"]),remitentes_lectura=random.choice([[],["@example.invalid"]])))
    v={k:random.choice([o for o in d if o not in th._META_CRIT]) for k,d in C.items() if random.random()<.8}
    r=th.cmd_scoring({"verdicts":v,"hard_rules":random.sample(sorted(base["hard_rules"]),2),"extra_points":random.randint(-5,5),"forzar_reply_needed":random.random()<.2,"tier_maximo":random.choice([None,"REVIEW"]),"remitente":"a@example.invalid","prioritario":random.random()<.3},cfg)
    if r["tier"]=="ARCHIVE": arch+=1; mal+=r["score"]>=base["tiers"]["reading_later"]
print("ARCHIVE:",arch,"con score de otro tier:",mal)
