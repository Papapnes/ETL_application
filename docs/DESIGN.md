# Accueil DataFlow Studio

## Contrat de conception

La demande est une interface épurée et animée inspirée d’Apple. Le produit reste un atelier de préparation de données : les actions prioritaires sont importer ses fichiers et explorer la démonstration. L’aperçu interactif compare les véritables données fictives fournies avec le projet et leur résultat calculé par le moteur ETL.

- Cibles visuelles : 1440 × 1000 et 390 × 844 ; contrôle supplémentaire en arabe et avec réduction des mouvements.
- Les deux actions doivent être visibles dans la première hauteur d’écran sur mobile et ordinateur.
- L’aperçu ne doit modifier ni les données importées ni la recette de l’utilisateur. Son changement de vue utilise un fragment pour éviter de relancer le service des comptes.
- Les titres longs doivent revenir à la ligne ; la page ne doit pas déborder horizontalement.
- Les animations d’entrée durent moins d’une seconde et s’arrêtent. Aucun défilement imposé, effet clignotant ou animation infinie. `prefers-reduced-motion` désactive les animations et transitions.
- Les commandes restent des widgets Streamlit natifs, utilisables au clavier. Les icônes décoratives utilisent la police Material Symbols déjà fournie par Streamlit.
- Les textes du produit sont disponibles en français, anglais et arabe. Les fichiers et données métier conservent leurs valeurs.

## Choix visuels

Une palette blanche et gris clair, un accent bleu #0066CC et du texte #1D1D1F. La police système évite un téléchargement supplémentaire et s’adapte à la plateforme. Des angles arrondis, des ombres mesurées et des changements de position courts signalent les éléments interactifs.

L’inspiration porte sur la hiérarchie, l’espace et la mise en avant du produit, observés sur https://www.apple.com/ca/fr/macbook-pro/. Aucun visuel, texte commercial ou marque Apple n’est réutilisé dans le produit.

## Skills et plugins examinés

| Ressource | Usage retenu |
| --- | --- |
| Developing with Streamlit | Thème natif, composants, fragments, état et tests AppTest, documentation de la version installée |
| ECC Frontend Design Direction | Direction graphique, contrat et contrôle visuel mobile/ordinateur |
| ECC Design System | Évalué pour les tokens et la cohérence ; une génération de système complet n’est pas nécessaire pour cette page |
| Plugin Management | Recherche des intégrations de design et d’animation disponibles |
| Figma, déjà installé | Utile pour une future maquette collaborative ; aucun transfert de code ou de données nécessaire ici |
| MagicPath, déjà installé | Utile pour un prototype React séparé ; intégration directe Streamlit retenue |
| GitHub | Branche, revue, vérifications automatiques et publication du code |
| Chrome DevTools | Rendu, interactions, affichage mobile, clavier et réduction des mouvements |
| Product Design, Adobe Express, VideoZero, AhaMotion | Examinés dans l’annuaire ; aucune installation nécessaire pour ce périmètre |

## États

L’accueil représente un espace vide et propose l’import ou la démonstration. Le mode sans compte reste explicitement signalé, de manière compacte. Les états de chargement, d’erreur, de données partielles, de succès et de permissions continuent d’utiliser les parcours natifs existants ; leurs calculs et contrôles ne changent pas.

Les styles spécifiques sont isolés dans `ui/landing.css`, principalement sous des classes du produit et des conteneurs nommés. Les personnalisations de widgets utilisent quelques `data-testid` Streamlit : elles doivent être revérifiées lors d’une mise à niveau majeure de Streamlit.
