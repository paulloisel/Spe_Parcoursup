const DATA_URL = "./data/formation-stats.json";

const formationSearch = document.querySelector("#formation-search");
const formationSelect = document.querySelector("#formation-select");
const specialityGrid = document.querySelector("#speciality-grid");
const formationCount = document.querySelector("#formation-count");
const specialityCount = document.querySelector("#speciality-count");
const resultsSummary = document.querySelector("#results-summary");
const resultsContainer = document.querySelector("#results");
const cardTemplate = document.querySelector("#result-card-template");
const pairTemplate = document.querySelector("#pair-row-template");

const percentFormatter = new Intl.NumberFormat("fr-FR", {
  style: "percent",
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
});

const signedNumberFormatter = new Intl.NumberFormat("fr-FR", {
  minimumFractionDigits: 1,
  maximumFractionDigits: 1,
  signDisplay: "always",
});

const integerFormatter = new Intl.NumberFormat("fr-FR");

let appData = null;
const selectedFormationSet = new Set();

function normalizePairId(spe1, spe2) {
  return [spe1, spe2].sort((left, right) => left.localeCompare(right, "fr")).join("::");
}

function getSelectedFormations() {
  return appData
    ? appData.formations.filter((formation) => selectedFormationSet.has(formation))
    : [];
}

function getSelectedSpecialities() {
  return Array.from(specialityGrid.querySelectorAll("input:checked")).map((input) => input.value);
}

function getSelectedPairIds(selectedSpecialities) {
  const ids = [];
  for (let index = 0; index < selectedSpecialities.length; index += 1) {
    for (let offset = index + 1; offset < selectedSpecialities.length; offset += 1) {
      ids.push(normalizePairId(selectedSpecialities[index], selectedSpecialities[offset]));
    }
  }
  return ids;
}

function formatRate(rate) {
  return percentFormatter.format(rate);
}

function formatPoints(value) {
  return `${signedNumberFormatter.format(value)} points`;
}

function formatYearlyStats(entries) {
  return entries
    .map((entry) => {
      if (!entry.hasData || entry.admissionRate === null) {
        return `${entry.year}: pas de données`;
      }

      return (
        `${entry.year}: ${formatRate(entry.admissionRate)} ` +
        `(${integerFormatter.format(entry.propositions)} propositions / ` +
        `${integerFormatter.format(entry.voeux)} vœux)`
      );
    })
    .join(" · ");
}

function updateCounts() {
  const formationTotal = selectedFormationSet.size;
  const specialityTotal = getSelectedSpecialities().length;
  formationCount.textContent = `${formationTotal} sélection${formationTotal > 1 ? "s" : ""}`;
  specialityCount.textContent = `${specialityTotal} sélection${specialityTotal > 1 ? "s" : ""}`;
}

function renderFormationOptions(searchTerm = "") {
  const normalizedTerm = searchTerm.trim().toLocaleLowerCase("fr");
  const visibleFormations = appData.formations.filter((formation) =>
    formation.toLocaleLowerCase("fr").includes(normalizedTerm)
  );

  formationSelect.replaceChildren(
    ...visibleFormations.map((formation) => {
      const option = document.createElement("option");
      option.value = formation;
      option.textContent = formation;
      option.selected = selectedFormationSet.has(formation);
      return option;
    })
  );

  if (visibleFormations.length === 0) {
    const option = document.createElement("option");
    option.textContent = "Aucune formation ne correspond à cette recherche.";
    option.disabled = true;
    formationSelect.append(option);
  }
}

function renderSpecialities() {
  specialityGrid.replaceChildren(
    ...appData.specialities.map((speciality) => {
      const label = document.createElement("label");
      label.className = "speciality-chip";

      const input = document.createElement("input");
      input.type = "checkbox";
      input.value = speciality;
      input.addEventListener("change", () => {
        updateCounts();
        renderResults();
      });

      const text = document.createElement("span");
      text.textContent = speciality;

      label.append(input, text);
      return label;
    })
  );
}

function buildEmptyState(message) {
  const empty = document.createElement("div");
  empty.className = "empty-state";
  empty.textContent = message;
  return empty;
}

function renderResults() {
  const selectedFormations = getSelectedFormations();
  const selectedSpecialities = getSelectedSpecialities();

  updateCounts();

  if (selectedFormations.length === 0) {
    resultsSummary.textContent = "Sélectionnez au moins une formation pour afficher les résultats.";
    resultsContainer.replaceChildren(
      buildEmptyState("Aucune formation sélectionnée pour le moment.")
    );
    return;
  }

  if (selectedSpecialities.length < 2) {
    resultsSummary.textContent = "Choisissez au moins deux spécialités pour générer les doublettes.";
    resultsContainer.replaceChildren(
      buildEmptyState("Il faut deux spécialités ou plus pour calculer un classement.")
    );
    return;
  }

  const selectedPairIds = new Set(getSelectedPairIds(selectedSpecialities));
  resultsSummary.textContent =
    `${selectedFormations.length} formation${selectedFormations.length > 1 ? "s" : ""} ` +
    `et ${selectedPairIds.size} doublette${selectedPairIds.size > 1 ? "s" : ""} potentielle${selectedPairIds.size > 1 ? "s" : ""}.`;

  const cards = selectedFormations.map((formation) => {
    const formationStats = appData.formationStats[formation];
    const pairRows = Object.entries(formationStats.pairs)
      .filter(([id]) => selectedPairIds.has(id))
      .map(([, pair]) => pair)
      .sort((left, right) => right.effectiveAdmissionRate - left.effectiveAdmissionRate);

    const fragment = cardTemplate.content.cloneNode(true);
    const details = fragment.querySelector("details");
    const name = fragment.querySelector(".formation-name");
    const meta = fragment.querySelector(".formation-meta");
    const years = fragment.querySelector(".formation-years");
    const pill = fragment.querySelector(".summary-pill");
    const list = fragment.querySelector(".pair-list");

    name.textContent = formation;
    meta.textContent =
      `Moyenne ${appData.metadata.includedYears.join("-")}: ` +
      `${formatRate(formationStats.normalAdmissionRate)} de chances d'avoir une proposition`;
    years.textContent = formatYearlyStats(formationStats.yearly);
    pill.textContent = pairRows.length > 0 ? `${pairRows.length} doublettes` : "0 doublette";

    if (pairRows.length === 0) {
      list.append(
        buildEmptyState(
          "Aucune donnée disponible pour les doublettes sélectionnées dans cette formation."
        )
      );
      return fragment;
    }

    list.replaceChildren(
      ...pairRows.map((pair) => {
        const pairFragment = pairTemplate.content.cloneNode(true);
        const label = pairFragment.querySelector(".pair-label");
        const volume = pairFragment.querySelector(".pair-volume");
        const warning = pairFragment.querySelector(".pair-warning");
        const rate = pairFragment.querySelector(".pair-rate");
        const advantage = pairFragment.querySelector(".pair-advantage");

        label.textContent = pair.label;
        volume.textContent = formatYearlyStats(pair.yearly);
        warning.hidden = !pair.lowSampleWarning;
        warning.textContent = pair.lowSampleWarning
          ? `Attention: cette doublette représente seulement ${formatRate(pair.candidateShare)} des vœux sur ${appData.metadata.includedYears.join("-")}.`
          : "";
        rate.textContent = `${formatRate(pair.effectiveAdmissionRate)} de chances d'avoir une proposition`;
        advantage.textContent = `Soit ${formatPoints(pair.admissionAdvantagePoints)} vs la moyenne`;
        advantage.classList.add(pair.admissionAdvantagePoints >= 0 ? "positive" : "negative");

        return pairFragment;
      })
    );

    details.addEventListener("toggle", () => {
      pill.textContent = details.open
        ? `${pairRows.length} doublettes`
        : `Ouvrir (${pairRows.length})`;
    });

    return fragment;
  });

  resultsContainer.replaceChildren(...cards);
}

async function init() {
  try {
    const response = await fetch(DATA_URL);
    if (!response.ok) {
      throw new Error(`HTTP ${response.status}`);
    }

    appData = await response.json();
    renderFormationOptions();
    renderSpecialities();
    updateCounts();
    renderResults();

    formationSearch.addEventListener("input", (event) => {
      renderFormationOptions(event.target.value);
      updateCounts();
      renderResults();
    });

    formationSelect.addEventListener("change", () => {
      const visibleFormations = Array.from(formationSelect.options)
        .filter((option) => option.value)
        .map((option) => option.value);
      const visibleSelection = new Set(
        Array.from(formationSelect.selectedOptions).map((option) => option.value)
      );

      visibleFormations.forEach((formation) => {
        if (visibleSelection.has(formation)) {
          selectedFormationSet.add(formation);
        } else {
          selectedFormationSet.delete(formation);
        }
      });

      updateCounts();
      renderResults();
    });
  } catch (error) {
    resultsSummary.textContent = "Le chargement des données a échoué.";
    resultsContainer.replaceChildren(
      buildEmptyState(
        "Impossible de charger les statistiques. Vérifiez que le fichier JSON a bien été généré dans docs/data/."
      )
    );
    console.error(error);
  }
}

init();
