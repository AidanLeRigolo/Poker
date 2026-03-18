import random

signe = ['D', 'S', 'H', 'C']
val = ['2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K', 'A']
jeu = [v + s for s in signe for v in val]

remplacement_affichage = {'D': '♦', 'S': '♠', 'H': '♥', 'C': '♣'}

def nettoyer_cartes(texte):
    texte = texte.upper().replace('♦', 'D').replace('♠', 'S').replace('♥', 'H').replace('♣', 'C')
    return [c[:-1] + c[-1] for c in texte.split()]

def afficher_cartes(cartes):
    cartes_affichees = []
    for carte in cartes:
        valeur, couleur = carte[:-1], carte[-1]
        symbole = remplacement_affichage.get(couleur, couleur)
        cartes_affichees.append(valeur + symbole)
    return ' '.join(cartes_affichees)

def eval_main(main):
    valeurs = [c[:-1] for c in main]
    couleurs = [c[-1] for c in main]
    valeurs_indices = sorted([val.index(v) for v in valeurs], reverse=True)
    compte_valeurs = {v: valeurs.count(v) for v in set(valeurs)}
    couleurs_count = {c: couleurs.count(c) for c in set(couleurs)}

    flush_couleur = None
    for couleur, count in couleurs_count.items():
        if count >= 5:
            flush_couleur = couleur
            break

    def chercher_quinte(valeurs_indices):
        uniques = sorted(set(valeurs_indices), reverse=True)
        for i in range(len(uniques) - 4):
            if uniques[i] - uniques[i + 4] == 4:
                return uniques[i]
        if set([12, 0, 1, 2, 3]).issubset(set(valeurs_indices)):
            return 3
        return None

    quinte_haute = chercher_quinte(valeurs_indices)

    quinte_flush_haute = None
    if flush_couleur:
        valeurs_flush = [val.index(c[:-1]) for c in main if c[-1] == flush_couleur]
        quinte_flush_haute = chercher_quinte(valeurs_flush)

    if quinte_flush_haute == 12:
        return (9, [12])
    if quinte_flush_haute is not None:
        return (8, [quinte_flush_haute])
    if 4 in compte_valeurs.values():
        v = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 4])
        return (7, [v])
    if 3 in compte_valeurs.values() and 2 in compte_valeurs.values():
        v3 = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 3])
        v2 = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 2])
        return (6, [v3, v2])
    if flush_couleur:
        flush_cards = sorted([val.index(c[:-1]) for c in main if c[-1] == flush_couleur], reverse=True)
        return (5, flush_cards[:5])
    if quinte_haute is not None:
        return (4, [quinte_haute])
    if 3 in compte_valeurs.values():
        v = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 3])
        kickers = sorted([val.index(k) for k, v_ in compte_valeurs.items() if v_ < 3], reverse=True)
        return (3, [v] + kickers[:2])
    if list(compte_valeurs.values()).count(2) >= 2:
        paires = sorted([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 2], reverse=True)
        kicker = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 1], default=0)
        return (2, paires[:2] + [kicker])
    if 2 in compte_valeurs.values():
        v = max([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 2])
        kickers = sorted([val.index(k) for k, v_ in compte_valeurs.items() if v_ == 1], reverse=True)
        return (1, [v] + kickers[:3])
    return (0, valeurs_indices[:5])

def comparer_main(score1, score2):
    if score1[0] != score2[0]:
        return score1[0] - score2[0]
    for a, b in zip(score1[1], score2[1]):
        if a != b:
            return a - b
    return 0

def simuler_partie(ma_main, commun, nbr_joueurs, essais=10000):
    deck = [c for c in jeu if c not in ma_main + commun]
    victoire = 0

    for _ in range(essais):
        random.shuffle(deck)
        cartes_restantes = commun.copy()
        adversaires = []

        for _ in range(nbr_joueurs - 1):
            adversaires.append([deck.pop(), deck.pop()])

        while len(cartes_restantes) < 5:
            cartes_restantes.append(deck.pop())

        score_joueur = eval_main(ma_main + cartes_restantes)
        scores_adv = [eval_main(adv + cartes_restantes) for adv in adversaires]

        if all(comparer_main(score_joueur, s) > 0 for s in scores_adv):
            victoire += 1

        deck += [c for adv in adversaires for c in adv]
        deck += [c for c in cartes_restantes if c not in commun]

    return victoire / essais * 100


def poker():
    try:
        nbr_joueurs = int(input("Nombre total de joueurs : "))
        main = nettoyer_cartes(input("Ta main : "))

        winrate = simuler_partie(main, [], nbr_joueurs)
        print(f"→ Pré-flop : {winrate:.2f}% | {100/nbr_joueurs:.2f}%")

        flop = nettoyer_cartes(input("Flop : "))
        winrate = simuler_partie(main, flop, nbr_joueurs)
        print(f"→ Après flop : {winrate:.2f}% | {100/nbr_joueurs:.2f}%")

        turn = flop + nettoyer_cartes(input("Turn : "))
        winrate = simuler_partie(main, turn, nbr_joueurs)
        print(f"→ Après turn : {winrate:.2f}% | {100/nbr_joueurs:.2f}%")

        river = turn + nettoyer_cartes(input("River : "))
        winrate = simuler_partie(main, river, nbr_joueurs)
        print(f"→ Après river : {winrate:.2f}% | {100/nbr_joueurs:.2f}%")

        poker()
    
    except ValueError:
        poker()


poker()
