# Spe_Parcoursup

## Goal

Create a webpage where someone can choose the best speciality in high school to get in a given formation.

## input

- the opendata dataset from parcoursup
- a "formation"
- a list of "spécialité" 

## Process

Step by step:

1. Read the columns of NICE_SPE_DF.parquet
2. Create the necessary HTML interactive page / webapp (really the easier way possible I would like to use githib pages to publish it easily if possible)


Create a plan to excute the following user workflow:
1. User select "formation" from the list of all formation => Only those are kept on the UI
2. User selects "speciality" from the list of "specialities" (see SPECIALISTIES.available in varaibles.py)
4. For each selected formation output the normal admission rate (admis/candidate) on the UI next to the formation name
5. For each selected formation, compute the impact of each speciality pair from spécialité that are selected (admis/candidates in who took this specility)
6. For each formation, compute the admission advantage (positive or negative) for each speciality pair
7. For each formation, compute the effective admission rate for each speciality pair based on previous results

## output 

Output the results as a list:

```text
[formation_1]: [normal_admission_rate]:
1. [highest_spe_pair]: [effective_admission_rate_for_this_pair] / [percentage_admission_advantage_compared–to_the–normal]
3. [2nd_highest_spe_pair]: [effective_admission_rate_for_this_pair] / [percentage_admission_advantage_compared–to_the–normal]
1. [3rd_highest_spe_pair]: [effective_admission_rate_for_this_pair] / [percentage_admission_advantage_compared–to_the–normal]
```

## example for Sciences Po (not formatted correctly but good logic):

```text

C’est pas du tout pour te faire stresser juste exemple de comparaison pour Sciences Po:

SPE INDIVIDUELLE:

HGGSP: 75,8% des candidatures contre 81% des retenus = +6,8% de chance d’être pris

LCE: 16,6% candidats/ 12,9% pris = -22,3% de chance qu’être pris

NSI (les chiffres sont trop faibles pour calculer, uniquement 69 candidats et 4 admis)

Maths: 27.3% candidats /31.4% admis = +15% de chance d’être pris

—
SPE ENSEMBLE

HGGSP / LCE: 11,4% candidats / 9,8% admis = -14% de chance d’être admis

HGGSP / NSI ou LCE/ NSI (pas assez de données)

HGGSP / Maths: 11.1% candidats / 17% admis = +53% de chances d’être admis

-

Alors il faut prendre ça avec des pincettes parce que cela dépend évidemment du profile de chacun mais si on prend Sciences Po et qu’on fait des moyenne (et j’ai juste pris cette école parce que j’étais curieux):

Taux admission normal: 9,94%

Si on ajoute la probabilité par filière:

HGGSP/LCE: 8,5% d’admission
HGGSP/NSI: impossible de calculer
LCE/NSI: impossible de calculer
HGGSP/Maths: 15,2% d’admission
```
