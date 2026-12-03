import random

class Noeud : 

  def __init__(self, nom, data, graphe):
    self.nom         = nom
    self.gr          = graphe
    self.niveau      = 1
    self.interet     = 1.0
    self.interetBase = 1.0
    self.parents     = []
    self.enfants     = []

  def charger(self, concepts, inventaire):
    pass
     
  def ajouterParent(self, noeud):
    self.parents.append(noeud)
    
  def ajouterEnfant(self, noeud):
    self.enfants.append(noeud)
    
  def consulterParents(self):
    return self.parents
    
  def consulterEnfants(self):
    return self.enfants
    
  def modifierInteret(self,interet):
    self.interet = interet
    self.interetBase = interet
    
  def ajouterInteret(self, dInteret):
    if(self.nom =="root"):
      return
    self.interet += dInteret
    self.interetBase += dInteret

  def consulterInteret(self):
    return self.interet
    
  def arc(self, noeud1, noeud2):
    return self.gr.arcs.get((noeud1.nom, noeud2.nom), None)
    
  def calculNiveau(self):
    if self.enfants == [] :
      return 0
    else:
      l = [noeud.calculNiveau() for noeud in self.enfants]
      self.niveau = 1 + max(l)
     # print(self.niveau)
      return self.niveau
      

      

class Objet(Noeud):
  def __init__(self, nom, tags, gr):
    Noeud.__init__(self,nom, tags, gr)
    self.tags     = tags
    self.niveau   = 0

  def calculInteret(self):
    if self.parents != [] : 
      self.interet = sum([p.consulterInteret() for p in self.consulterParents()])    

# ========================================================

class Graphe :

  def __init__(self):
    self.noeuds  = {}
    self.arcs    = {}
    self.root    = None
    self.niveaux = []

  def calculerObjetsDInteret(self, n=999):
    resultat = sorted(self.niveaux[0], key=self.calculerInteretObjet, reverse=True)

    if(n>len(resultat)):
      return resultat
    else:
      return resultat[:n]

  def calculerObjetsLesPlusInteressants(self,n=999):
    return self.calculerObjetsDInteret(n)

  # Section 2 - Question 3 : sélection probabiliste des oeuvres selon leur intérêt
  def calculerObjetsProbabiliste(self, n=999, objets=None, exposant=2):
    candidats = list(objets) if objets is not None else list(self.niveaux[0])
    if len(candidats) == 0 or n <= 0:
      return []

    for o in candidats:
      self.calculerInteretObjet(o)

    nb = min(n, len(candidats))
    selection = []
    poids = [max(0.0, o.consulterInteret()) ** exposant for o in candidats]

    while len(selection) < nb and len(candidats) > 0:
      total = sum(poids)
      if total <= 0:
        idx = random.randrange(len(candidats))
      else:
        choisi = random.choices(range(len(candidats)), weights=poids, k=1)[0]
        idx = choisi
      selection.append(candidats.pop(idx))
      poids.pop(idx)

    return selection
 
  # Méthode qui calcule l'intérêt d'un objet o
  # A modifier selon la méthode utilisée

  def calculerInteretObjet(self, o):
    interet = 0.0
    for tag in o.consulterParents():
      w = o.arc(o, tag)
      if w is None:
        w = 1.0
      interet += tag.consulterInteret() * w
    o.modifierInteret(interet)  

    return interet

  # Obtenir une référence sur un noeud connaissant son nom
  # ------------------------------------------------------
  def obtenirNoeudConnaissantNom(self,nom):
    return self.noeuds.get(nom, None)

  # Obtenir une liste des références sur les objets dans la taxonomie (niveau 0)
  # ----------------------------------------------------------------------------
  def consulterObjets(self):
    return self.niveaux[0]

  # Obtenir une liste des références sur les tags dans la taxonomie (niveau 1)
  # --------------------------------------------------------------------------
  def consulterTags(self):
    return self.niveaux[1]

  def consulterNiveau(self,i):
    return self.niveaux[i]
    
  # Obtenir un dictionnaire dont les clés sont les noms des noeuds d'un niveau i et les 
  # valeurs associées les degrés d'intérêt pour ces noeuds
  # -----------------------------------------------------------------------------------
  def montrerDoiNiveau(self,i):
    return dict((n.nom,n.interet) for n in self.niveaux[i])

  # Ajoût au graphe d'un noeud appelé nom caractérisé par les données data
  # ---------------------------------------------------------------------- 
  def ajouterNoeud(self, nom, data):
    if not nom in self.noeuds : 
      noeud = Noeud(nom, data, self)
      self.noeuds[noeud.nom] = noeud
      return noeud
    else:
      return self.noeuds[nom]

  # Ajoût au graphe d'un noeud terminal appelé nom caractérisé par les données data
  # -------------------------------------------------------------------------------  
  def ajouterObjet(self, nom, data):
    if not nom in self.noeuds : 
      noeud = Objet(nom, data, self)
      self.noeuds[noeud.nom] = noeud
      return noeud
    else:
      return self.noeuds[nom]

  # Ajoût d'un arc (arête orientée) entre les noeuds référencés par noeud1 et noeud2
  # Cet arc est valué par w
  # --------------------------------------------------------------------------------
  def ajouterArc(self, noeud1, noeud2, w):
    self.arcs[(noeud1.nom, noeud2.nom)] = w 	  
    if noeud2 not in noeud1.parents:
      noeud1.ajouterParent(noeud2)
    if noeud1 not in noeud2.enfants:
      noeud2.ajouterEnfant(noeud1)
  
  # Structuration en niveaux du graphe
  # ----------------------------------  
  def calculNiveau(self):
    n = self.root.calculNiveau()
    

    self.niveaux = [[] for i in range(n+1)]
    for noeud in self.noeuds.values() : 
      #print(">>>> ", noeud.nom, " > ", noeud.niveau)
      self.niveaux[noeud.niveau].append(noeud)

  def interetObjets(self):
    pass

 
  def asynchrone(self, o, tau=0.2, verbose=True):
    C = 0.0
    R = 0.0
    if verbose:
      print("ASYNCHRONE => ", o.nom)

    tags = self.consulterTags()
    if len(tags) == 0:
      return

    parents_tags = []
    for p in o.consulterParents():
      if p in tags:
        if p not in parents_tags:
          parents_tags.append(p)
      else:
        for e in p.consulterEnfants():
          if e in tags and e not in parents_tags:
            parents_tags.append(e)

    if len(parents_tags) == 0:
      return

    for tag in tags:
      C += tau * tag.interetBase
    R = C / len(parents_tags)

    for tag in tags:
      if tag in parents_tags:
        tag.interetBase += R - tau * tag.interetBase
      else:
        tag.interetBase += -tau * tag.interetBase
      tag.interet = tag.interetBase

  def synchrone(self, sigma=0.1, verbose=True):
    if verbose:
      print("SYNCHRONE")
    I_high = []
    I_low = []
    total_interet = 0.0
    aux_interet = 0.0
    tags = self.consulterTags()
    if len(tags) == 0:
      return

    I_avg = sum(tag.interetBase for tag in tags) / len(tags)

    for tag in tags:
      if tag.interetBase > I_avg:
        I_high.append(tag)
      elif tag.interetBase < I_avg:
        I_low.append(tag)

    for tag in I_high:
      aux_interet = sigma * (tag.interetBase - I_avg)
      total_interet += aux_interet
      tag.interetBase -= aux_interet
      tag.interet = tag.interetBase

    if len(I_low) != 0:
      interet_aug = total_interet / len(I_low)
      for tag in I_low:
        tag.interetBase += interet_aug
        tag.interet = tag.interetBase

  def calculInteretMax(self):
    l = [noeud.interet for noeud in self.noeuds.values() if noeud.nom != "root"]
    if len(l) == 0:
      return 0.0
    return max(l)
    
  def normalisationInteret(self):
    interetMax = self.calculInteretMax()
    if interetMax <= 0:
      return
    for noeud in self.noeuds.values():
      if noeud.nom != "root":
        noeud.interet = noeud.interet / interetMax

  # Méthode de propagation vers le haut dans le graphe des degrés d'intérêt      
  def calculUpInteret(self):
    if len(self.niveaux) <= 2:
      return

    # Niveau 0 : agrégation depuis les tags directs
    for o in self.niveaux[0]:
      if len(o.consulterParents()) > 0:
        somme = 0.0
        for p in o.consulterParents():
          w = o.arc(o, p)
          if w is None:
            w = 1.0
          somme += p.interetBase * w
        o.interet = somme / len(o.consulterParents())

    # Niveau 1 : tags conservent leur intérêt issu de asynchrone/synchrone
    for tag in self.niveaux[1]:
      tag.interet = tag.interetBase

    # Niveaux >= 2 : propagation ascendante vers les concepts plus abstraits (hors root)
    for lvl in range(2, len(self.niveaux)):
      for noeud in self.niveaux[lvl]:
        if noeud.nom == "root":
          continue
        enfants = [e for e in noeud.consulterEnfants() if e.niveau == lvl - 1]
        if len(enfants) == 0:
          enfants = noeud.consulterEnfants()
        if len(enfants) > 0:
          somme = 0.0
          for e in enfants:
            w = noeud.arc(e, noeud)
            if w is None:
              w = 1.0
            somme += e.consulterInteret() * w
          noeud.interet = somme / len(enfants)

  # Méthode de propagation vers le bas dans le graphe des degrés d'intérêt         
  def calculDownInteret(self, beta=0.4):
    if len(self.niveaux) <= 2:
      for o in self.niveaux[0]:
        self.calculerInteretObjet(o)
      return

    # Propagation descendante des concepts abstraits vers les tags (hors root)
    for lvl in range(len(self.niveaux) - 1, 0, -1):
      for noeud in self.niveaux[lvl]:
        if noeud.nom == "root":
          continue
        parents = [p for p in noeud.consulterParents() if p.nom != "root"]
        if len(parents) > 0:
          somme = 0.0
          for p in parents:
            w = noeud.arc(noeud, p)
            if w is None:
              w = 1.0
            somme += p.consulterInteret() * w
          moy_parents = somme / len(parents)
          base = noeud.interetBase if lvl == 1 else noeud.interet
          noeud.interet = (1.0 - beta) * base + beta * moy_parents

    # Mise à jour finale des oeuvres au niveau 0
    for o in self.niveaux[0]:
      self.calculerInteretObjet(o)
