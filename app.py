from pathlib import Path

import pandas as pd
import streamlit as st

st.set_page_config(page_title="Services publics numériques - Togo", layout="wide")

DOSSIER = Path(__file__).parent
LIRE = dict(sep=";", encoding="utf-8-sig")


def pct(x):
    return f"{x * 100:.1f} %".replace(".", ",")


@st.cache_data
def charger():
    ref = pd.read_csv(DOSSIER / "data_clean/referentiel_territorial.csv", **LIRE)
    cov = pd.read_csv(DOSSIER / "data_clean/couverture_connectivite.csv", **LIRE)
    cat = pd.read_csv(DOSSIER / "data_clean/catalogue_services.csv", **LIRE)[["service_id", "nom_service"]]
    reg = ref[["commune_id", "region"]]

    tr = pd.read_csv(DOSSIER / "data_clean/transactions_propres.csv", **LIRE).merge(reg, on="commune_id", how="left")
    tk = pd.read_csv(DOSSIER / "data_clean/tickets_propres.csv", **LIRE).merge(cat, on="service_id", how="left").merge(reg, on="commune_id", how="left")
    en = pd.read_csv(DOSSIER / "data_clean/enquete_propre.csv", **LIRE).merge(cat, on="service_id", how="left").merge(reg, on="commune_id", how="left")
    cs = pd.read_csv(DOSSIER / "data_clean/campagnes_propres.csv", **LIRE).merge(reg, on="commune_id", how="left")
    fiches = pd.read_csv(DOSSIER / "docs/fiches_kpi.csv", **LIRE)

    tr["region"] = tr["region"].fillna("Non renseignée")
    tk["region"] = tk["region"].fillna("Non renseignée")
    en["region"] = en["region"].fillna("Non renseignée")
    cs["region"] = cs["region"].fillna("Non renseignée")

    tr["terminee"] = tr["statut_transaction"] == "Terminée"
    tr["rejetee"] = tr["statut_transaction"] == "Rejetée"
    tr["abandonnee"] = tr["statut_transaction"] == "Abandonnée"
    tk["resolu"] = tk["statut_ticket"] == "Résolu"
    return tr, tk, en, cs, ref, cov, fiches


tr, tk, en, cs, ref, cov, fiches = charger()

# ---------- Filtres (barre latérale) ----------
st.sidebar.title("Filtres")
mois = sorted(tr.loc[tr["mois"] != "2026-12", "mois"].unique())
debut, fin = st.sidebar.select_slider("Période (mois)", options=mois, value=(mois[0], mois[-1]))
services = st.sidebar.multiselect("Service", sorted(tr["nom_service"].unique()), default=sorted(tr["nom_service"].unique()))
canaux = st.sidebar.multiselect("Canal (transactions)", sorted(tr["canal"].unique()), default=sorted(tr["canal"].unique()))
regions = st.sidebar.multiselect("Région", sorted(tr["region"].unique()), default=sorted(tr["region"].unique()))
st.sidebar.caption("Le canal ne filtre que les transactions. Les tickets et l'enquête suivent période, service et région. Les campagnes suivent période et région. Décembre 2026 est exclu (1 seul jour de données).")

f = tr[(tr["mois"] >= debut) & (tr["mois"] <= fin) & tr["nom_service"].isin(services) & tr["canal"].isin(canaux) & tr["region"].isin(regions)]
t = tk[(tk["mois"] >= debut) & (tk["mois"] <= fin) & tk["nom_service"].isin(services) & tk["region"].isin(regions)]
e = en[(en["mois"] >= debut) & (en["mois"] <= fin) & en["nom_service"].isin(services) & en["region"].isin(regions)]
c = cs[(cs["mois"] >= debut) & (cs["mois"] <= fin) & cs["region"].isin(regions)]

# ---------- Calculs communs ----------
clo = f[f["statut_transaction"] != "En cours"]
ter = f[f["terminee"] & f["ecart_delai_jours"].notna()].copy()
ter["en_retard"] = ter["ecart_delai_jours"] > 0
valides = e[e["satisfaction_globale"].notna()]
c_valides = c[c["personnes_touchees"].notna()]

reussite = clo["terminee"].mean()
abandon = clo["abandonnee"].mean()
respect = (ter["ecart_delai_jours"] <= 0).mean()
numerique = (f["canal"] != "Guichet assisté").mean()
resolu = t["resolu"].mean()
satisfaits = (valides["satisfaction_globale"] >= 4).mean()
interaction = c_valides["interactions"].sum() / c_valides["personnes_touchees"].sum()

st.title("Services publics numériques au Togo")
st.caption("Données synthétiques : ce ne sont pas des statistiques officielles. Les chiffres montrent des associations, pas des causes.")

onglets = st.tabs(["Vue exécutive", "Adoption et transactions", "Qualité de service", "Expérience et territoires", "Sensibilisation"])

# ---------- 1. Vue exécutive ----------
with onglets[0]:
    a, b, c3, d, e5 = st.columns(5)
    a.metric("Transactions", f"{len(f):,}".replace(",", " "))
    b.metric("Taux de réussite", pct(reussite), help="Terminées / (terminées + rejetées + abandonnées)")
    c3.metric("Respect du délai cible", pct(respect), help="Terminées dans le délai cible / terminées avec un délai connu")
    d.metric("Tickets résolus", pct(resolu), help="Tickets au statut Résolu / tous les tickets")
    e5.metric("Usagers satisfaits", pct(satisfaits), help="Notes 4 ou 5 / réponses valides")
    a, b, c3 = st.columns(3)
    a.metric("Taux d'abandon", pct(abandon))
    b.metric("Part des canaux numériques", pct(numerique))
    c3.metric("Taux d'interaction des campagnes", pct(interaction))

    st.subheader("Évolution mensuelle des transactions")
    st.line_chart(f.groupby("mois").size())

    st.subheader("Points d'attention (calculés avec les filtres actuels)")
    st.warning(f"Seulement {pct(respect)} des transactions terminées respectent le délai cible.")
    st.warning(f"{pct(1 - resolu)} des tickets ne sont pas résolus.")
    st.info(f"{pct(abandon)} des transactions clôturées sont abandonnées.")
    st.caption(f"Contrôle : {f['statut_transaction'].value_counts().sum()} statuts comptés pour {len(f)} transactions.")

# ---------- 2. Adoption et transactions ----------
with onglets[1]:
    gauche, droite = st.columns(2)
    gauche.subheader("Transactions par service")
    gauche.bar_chart(f.groupby("nom_service").size().sort_values())
    droite.subheader("Transactions par statut")
    droite.bar_chart(f["statut_transaction"].value_counts())

    st.subheader("Transactions par mois et par canal")
    st.bar_chart(pd.crosstab(f["mois"], f["canal"]))

    st.subheader("Part de chaque canal (%)")
    st.dataframe((f["canal"].value_counts(normalize=True) * 100).round(1).rename("part_%"))

# ---------- 3. Qualité de service ----------
with onglets[2]:
    st.subheader("Réussite, abandon et rejet par service (%)")
    perf = clo.groupby("nom_service").agg(clotures=("terminee", "size"), reussite=("terminee", "mean"), abandon=("abandonnee", "mean"), rejet=("rejetee", "mean"))
    perf[["reussite", "abandon", "rejet"]] = (perf[["reussite", "abandon", "rejet"]] * 100).round(1)
    st.dataframe(perf.sort_values("reussite"))

    gauche, droite = st.columns(2)
    gauche.subheader("Part des transactions terminées en retard (%)")
    retard = ter.groupby("nom_service")["en_retard"].mean().mul(100).round(1).sort_values()
    gauche.bar_chart(retard)
    droite.subheader("Délai médian et délai cible (jours)")
    delais = ter.groupby("nom_service").agg(delai_median=("delai_traitement_jours", "median"), delai_cible=("delai_cible_jours", "first"))
    droite.dataframe(delais)

    st.subheader("Tickets d'assistance")
    gauche, droite = st.columns(2)
    categories = t.groupby("categorie_ticket").agg(tickets=("ticket_id", "size"), resolus=("resolu", "mean"), delai_median_h=("delai_resolution_heures", "median"))
    categories["resolus"] = (categories["resolus"] * 100).round(1)
    gauche.bar_chart(categories["tickets"].sort_values())
    droite.dataframe(categories.rename(columns={"resolus": "résolus_%"}))
    st.bar_chart(t["statut_ticket"].value_counts())

# ---------- 4. Expérience et territoires ----------
with onglets[3]:
    gauche, droite = st.columns(2)
    gauche.subheader("Satisfaction moyenne par service (1 à 5)")
    gauche.bar_chart(valides.groupby("nom_service")["satisfaction_globale"].mean().round(2).sort_values())
    droite.subheader("Satisfaction moyenne par région (1 à 5)")
    droite.bar_chart(valides.groupby("region")["satisfaction_globale"].mean().round(2))
    st.caption(f"{len(valides)} réponses valides. Environ 100 réponses par service : écarts à lire avec prudence.")

    st.subheader("Transactions pour 1 000 habitants, par région")
    tx_region = f[f["region"] != "Non renseignée"].groupby("region").size()
    pop_region = ref.groupby("region")["population_estimee"].sum()
    st.bar_chart((tx_region / pop_region * 1000).round(2))
    st.caption("Le niveau absolu n'a pas de sens (échantillon). On compare seulement les territoires entre eux.")

    st.subheader("Connectivité et usage (1 point = 1 commune)")
    par_commune = f.groupby("commune_id").size().rename("transactions")
    communes = ref.merge(cov, on="commune_id").merge(par_commune, on="commune_id", how="left")
    communes["transactions"] = communes["transactions"].fillna(0)
    communes["tx_pour_1000_hab"] = communes["transactions"] / communes["population_estimee"] * 1000
    st.scatter_chart(communes, x="indice_accessibilite_numerique", y="tx_pour_1000_hab")
    colonnes = ["couverture_4g_pct", "couverture_internet_fixe_pct", "debit_median_mbps", "indice_accessibilite_numerique"]
    st.dataframe(communes[["tx_pour_1000_hab"] + colonnes].corr(method="spearman").loc[["tx_pour_1000_hab"], colonnes].round(2))
    st.caption("Corrélation de Spearman. Association, pas cause. Une seule année de mesure par commune, différente selon les communes.")

# ---------- 5. Sensibilisation ----------
with onglets[4]:
    st.warning("Sous réserve de qualité : 3 campagnes sans portée valide sont exclues et aucun lien n'existe avec les transactions. L'effet des campagnes sur l'usage ne peut pas être démontré.")
    par_canal = c_valides.groupby("canal_diffusion").agg(campagnes=("campagne_id", "size"), personnes_touchees=("personnes_touchees", "sum"), interactions=("interactions", "sum"), inscriptions=("clics_ou_inscriptions", "sum"))
    par_canal["taux_interaction_%"] = (par_canal["interactions"] / par_canal["personnes_touchees"] * 100).round(1)
    par_canal["taux_inscription_%"] = (par_canal["inscriptions"] / par_canal["personnes_touchees"] * 100).round(1)
    gauche, droite = st.columns(2)
    gauche.subheader("Taux d'interaction par canal (%)")
    gauche.bar_chart(par_canal["taux_interaction_%"])
    droite.subheader("Portée par canal (personnes touchées)")
    droite.bar_chart(par_canal["personnes_touchees"])
    st.dataframe(par_canal)

    par_region = c_valides.groupby("region").agg(campagnes=("campagne_id", "size"), personnes_touchees=("personnes_touchees", "sum"), interactions=("interactions", "sum"))
    par_region["taux_interaction_%"] = (par_region["interactions"] / par_region["personnes_touchees"] * 100).round(1)
    st.subheader("Par région")
    st.dataframe(par_region)

# ---------- Définitions ----------
with st.expander("Définitions, formules et limites des KPI"):
    st.dataframe(fiches[["code", "nom", "definition", "formule", "unite", "limites"]])
