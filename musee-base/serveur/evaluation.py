import json
import os
import random

import graphe


def charger_graphe(chemin_concepts="concepts.csv", chemin_inventaire="inventaire.json"):
  """Charge la taxonomie et les tableaux dans une nouvelle instance de Graphe."""
  dossier = os.path.dirname(os.path.abspath(__file__))
  if not os.path.isabs(chemin_concepts):
    chemin_concepts = os.path.join(dossier, chemin_concepts)
  if not os.path.isabs(chemin_inventaire):
    chemin_inventaire = os.path.join(dossier, chemin_inventaire)

  gr = graphe.Graphe()
  gr.root = gr.ajouterNoeud("root", None)

  with open(chemin_concepts, "r") as f:
    for ligne in f:
      mots = [m.strip() for m in ligne.split(",")]
      if len(mots) < 2 or mots[0] == "":
        continue
      fils = mots[0]
      pere = mots[1]
      poids = float(mots[2]) if len(mots) > 2 and mots[2] != "" else 1.0
      noeud_pere = gr.ajouterNoeud(pere, None)
      noeud_fils = gr.ajouterNoeud(fils, None)
      gr.ajouterArc(noeud_fils, noeud_pere, poids)

  with open(chemin_inventaire, "r") as f:
    data = json.load(f)

  tableaux = data["tableaux"]
  for cle in tableaux:
    tags = tableaux[cle][6]
    noeud_objet = gr.ajouterObjet(cle, tags[:])
    for concept in tags:
      noeud_concept = gr.ajouterNoeud(concept, None)
      gr.ajouterArc(noeud_objet, noeud_concept, 1.0)

  gr.calculNiveau()
  return gr


def oeuvre_correspond(obj, cibles):
  for tag in obj.tags:
    if tag in cibles:
      return True
  return False


def choisir_salle(gr, deja_places, mode, capacite=8, rng=None, avec_taxonomie=True):
  disponibles = [o for o in gr.consulterObjets() if o.nom not in deja_places]
  if len(disponibles) == 0:
    return []

  if mode == "aleatoire":
    return rng.sample(disponibles, min(capacite, len(disponibles)))

  if avec_taxonomie:
    gr.calculUpInteret()
    gr.calculDownInteret()

  if mode == "probabiliste":
    return gr.calculerObjetsProbabiliste(capacite, disponibles)

  # Mode deterministe
  ordres = gr.calculerObjetsDInteret()
  return [o for o in ordres if o.nom not in deja_places][:capacite]


def simuler_visite(cibles, mode="probabiliste", avec_taxonomie=True,
                   nb_salles=6, capacite=8, tau=0.2, sigma=0.1,
                   max_clics_salle=2, seed=0):
  """Simule la visite d'un visiteur virtuel attiré par un ensemble de tags."""
  rng = random.Random(seed)
  random.seed(seed)
  gr = charger_graphe()

  deja_places = set()
  precision_par_salle = []
  total_cibles_musee = sum(1 for o in gr.consulterObjets() if oeuvre_correspond(o, cibles))
  trouves_cumul = 0

  for s in range(nb_salles):
    # Salle initiale (0,0) : contenu initial avant les interactions
    mode_courant = "aleatoire" if s == 0 else mode
    salle = choisir_salle(gr, deja_places, mode_courant, capacite, rng, avec_taxonomie)
    if len(salle) == 0:
      break

    for o in salle:
      deja_places.add(o.nom)

    pertinents = [o for o in salle if oeuvre_correspond(o, cibles)]
    trouves_cumul += len(pertinents)
    precision_par_salle.append(len(pertinents) / len(salle))

    # Le visiteur interagit avec les oeuvres qui correspondent a ses centres d'interet
    for o in pertinents[:max_clics_salle]:
      gr.asynchrone(o, tau=tau, verbose=False)

    # Amortissement periodique (tictac)
    if sigma > 0:
      gr.synchrone(sigma=sigma, verbose=False)

  rappel = trouves_cumul / total_cibles_musee if total_cibles_musee > 0 else 0.0
  return precision_par_salle, rappel


def experience_section2_q1_q2(seed=42):
  """Section 2 Q1 & Q2 : test sur un tag aleatoire et verification du debordement entre salles."""
  print("\n============================================================")
  print("EXPERIENCE 1 : Section 2 - Q1 & Q2 (Mot-cle aleatoire + debordement)")
  print("============================================================")
  rng = random.Random(seed)
  gr = charger_graphe()

  # Choisir un tag ayant au moins 10 oeuvres pour observer le debordement sur 2 salles
  tags_candidats = []
  for tag in gr.consulterTags():
    nb = sum(1 for o in gr.consulterObjets() if tag in o.consulterParents())
    if nb >= 10:
      tags_candidats.append((tag, nb))

  tag_choisi, nb_oeuvres = rng.choice(tags_candidats)
  for n in gr.noeuds.values():
    if n.niveau >= 1:
      n.modifierInteret(0.0)
  tag_choisi.modifierInteret(1.0)

  ordres = gr.calculerObjetsDInteret()
  salle1 = ordres[:8]
  salle2 = ordres[8:16]

  ok1 = sum(1 for o in salle1 if tag_choisi in o.consulterParents())
  ok2 = sum(1 for o in salle2 if tag_choisi in o.consulterParents())

  print(f"Tag selectionne aleatoirement : '{tag_choisi.nom}' ({nb_oeuvres} oeuvres dans la base)")
  print(f"Salle 1 (capacite 8) : {ok1}/8 oeuvres correspondent au tag -> {[o.nom for o in salle1]}")
  print(f"Salle 2 (suite, 8)   : {ok2}/8 oeuvres correspondent au tag -> {[o.nom for o in salle2]}")


def experience_adaptation_globale(nb_runs=30):
  """Section 6 : comparaison Aleatoire vs 2 niveaux vs Taxonomie 5 niveaux (det. & prob.)."""
  print("\n============================================================")
  print("EXPERIENCE 2 : Adaptation aux profils de visiteurs (moyenne sur 30 visites)")
  print("============================================================")

  profils = {
      "Peintre (Manet)": {"Manet"},
      "Theme (spectacle)": {"spectacle"},
      "Categorie (campagne)": {"campagne", "village", "forêt", "eau"},
      "Groupe (P3 peintres)": {"Monet", "Pissaro", "Renoir", "Sisley"},
  }

  configurations = [
      ("Aleatoire (S1)", "aleatoire", False),
      ("2 niveaux det. (S2-S4)", "deterministe", False),
      ("5 niveaux det. (S5)", "deterministe", True),
      ("5 niveaux prob. (S5+Q3)", "probabiliste", True),
  ]

  for nom_profil, cibles in profils.items():
    print(f"\n--- Profil : {nom_profil} ---")
    for label, mode, taxo in configurations:
      toutes_precisions = []
      rappels = []
      for seed in range(nb_runs):
        prec, rap = simuler_visite(cibles, mode=mode, avec_taxonomie=taxo,
                                   nb_salles=6, capacite=8, seed=seed)
        toutes_precisions.append(prec)
        rappels.append(rap)

      moy_salles = []
      for i in range(6):
        moy_salles.append(round(sum(p[i] for p in toutes_precisions) / nb_runs, 3))
      # Adaptation moyenne dans les 3 salles suivant la salle initiale (salles 1, 2, 3)
      moy_adap = sum(sum(p[1:4]) / 3.0 for p in toutes_precisions) / nb_runs
      moy_rappel = sum(rappels) / nb_runs
      print(f"  {label:26s} | P@8(S1-S3)={moy_adap:.3f} | Rappel@6={moy_rappel:.3f} | Par salle={moy_salles}")


def experience_generalisation_taxonomie():
  """Section 5 : verifie la propagation vers des tags freres apres un clic unique."""
  print("\n============================================================")
  print("EXPERIENCE 3 : Generalisation via la taxonomie (clic unique sur MON04)")
  print("============================================================")

  gr_2 = charger_graphe()
  mon04_2 = gr_2.obtenirNoeudConnaissantNom("MON04")  # tags: port, promenade, Monet
  gr_2.asynchrone(mon04_2, tau=0.2, verbose=False)
  gr_2.calculerObjetsDInteret()

  gr_5 = charger_graphe()
  mon04_5 = gr_5.obtenirNoeudConnaissantNom("MON04")
  gr_5.asynchrone(mon04_5, tau=0.2, verbose=False)
  gr_5.calculUpInteret()
  gr_5.calculDownInteret()

  tags_a_observer = ["Monet", "Sisley", "Renoir", "Pissaro", "port", "côte", "mer", "Manet", "Degas"]
  print("Tag        | 2 niveaux | 5 niveaux (apres propagation)")
  print("-----------+-----------+------------------------------")
  for nom_tag in tags_a_observer:
    v2 = gr_2.obtenirNoeudConnaissantNom(nom_tag).consulterInteret()
    v5 = gr_5.obtenirNoeudConnaissantNom(nom_tag).consulterInteret()
    print(f"{nom_tag:10s} | {v2:9.3f} | {v5:9.3f}")

  # Verifier le rang d'une oeuvre de Pissarro (PIS01) ou Sisley (SIS08) non cliquee
  ord2 = [o.nom for o in gr_2.calculerObjetsDInteret()]
  ord5 = [o.nom for o in gr_5.calculerObjetsDInteret()]
  print(f"\nRang de SIS08 (Sisley, côte) : 2 niveaux = #{ord2.index('SIS08')+1} | 5 niveaux = #{ord5.index('SIS08')+1}")
  print(f"Rang de PIS01 (Pissaro)      : 2 niveaux = #{ord2.index('PIS01')+1} | 5 niveaux = #{ord5.index('PIS01')+1}")


def experience_parametres_tau_sigma_et_changement(nb_runs=25):
  """Sections 3, 4 & 6 : influence de tau et sigma lors d'un changement d'interet."""
  print("\n============================================================")
  print("EXPERIENCE 4 : Influence de tau et sigma + Changement d'interet")
  print("============================================================")
  print("(Salles 0-2 : interet='campagne' | Salles 3-7 : bascule vers 'spectacle')")

  cibles_phase1 = {"campagne", "village", "forêt", "eau"}
  cibles_phase2 = {"spectacle"}

  configs = [
      (0.05, 0.1),
      (0.20, 0.1),
      (0.50, 0.1),
      (0.20, 0.0),
      (0.20, 0.3),
  ]

  for tau, sigma in configs:
    prec_p1 = []
    prec_p2 = []
    for seed in range(nb_runs):
      rng = random.Random(seed)
      random.seed(seed)
      gr = charger_graphe()
      deja_places = set()
      p1_scores = []
      p2_scores = []

      for s in range(8):
        # Pause temporelle lors du changement d'interet (plusieurs tops d'horloge sans clic)
        if s == 3 and sigma > 0:
          for _ in range(5):
            gr.synchrone(sigma=sigma, verbose=False)

        cibles = cibles_phase1 if s < 3 else cibles_phase2
        mode_courant = "aleatoire" if s == 0 else "probabiliste"
        salle = choisir_salle(gr, deja_places, mode_courant, 8, rng, avec_taxonomie=True)
        for o in salle:
          deja_places.add(o.nom)
        pertinents = [o for o in salle if oeuvre_correspond(o, cibles)]
        score = len(pertinents) / len(salle)
        if 1 <= s <= 2:
          p1_scores.append(score)
        elif s >= 4:
          p2_scores.append(score)

        for o in pertinents[:2]:
          gr.asynchrone(o, tau=tau, verbose=False)
        if sigma > 0:
          gr.synchrone(sigma=sigma, verbose=False)

      prec_p1.append(sum(p1_scores) / len(p1_scores))
      prec_p2.append(sum(p2_scores) / len(p2_scores))

    moy1 = sum(prec_p1) / len(prec_p1)
    moy2 = sum(prec_p2) / len(prec_p2)
    print(f"  tau={tau:.2f}, sigma={sigma:.2f} | Phase 1 (S1-S2)={moy1:.3f} | Reconversion Phase 2 (S4-S7)={moy2:.3f}")


if __name__ == "__main__":
  experience_section2_q1_q2()
  experience_adaptation_globale()
  experience_generalisation_taxonomie()
  experience_parametres_tau_sigma_et_changement()
