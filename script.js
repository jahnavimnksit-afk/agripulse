// ============================================
// DOMAIN LOGIC: THRESHOLDS & CROP SPECS
// ============================================

// Universal Nutrient Thresholds (Deficiency Triggers)
const universalThresholds = {
  nitrogen: {
    value: 20,
    fert: "Apply Urea Fertilizer",
    label: "Nitrogen (N)",
    description: "Urea supplies vital Nitrogen, helping plants grow healthy leaves and stems."
  },
  phosphorus: {
    value: 15,
    fert: "Apply DAP (Diammonium Phosphate)",
    label: "Phosphorus (P)",
    description: "DAP gives essential Phosphorus, which helps roots and seeds develop strongly."
  },
  potassium: {
    value: 150,
    fert: "Apply MOP (Muriate of Potash)",
    label: "Potassium (K)",
    description: "MOP provides Potassium, making plants more disease-resistant and improving crop quality."
  }
};

// Crop-Specific Ideal Ranges & Key Nutrients
const cropSpecs = {
  TOMATO: {
    phMin: 6.0,
    phMax: 7.0,
    key: "potassium",
    keyThresh: 200,
    keyLabel: "Potassium (K)",
    name: "Tomato"
  },
  WHEAT: {
    phMin: 6.0,
    phMax: 7.5,
    key: "nitrogen",
    keyThresh: 30,
    keyLabel: "Nitrogen (N)",
    name: "Wheat"
  },
  RICE: {
    phMin: 5.0,
    phMax: 6.5,
    key: "phosphorus",
    keyThresh: 25,
    keyLabel: "Phosphorus (P)",
    name: "Rice"
  },
  MAIZE: {
    phMin: 5.8,
    phMax: 7.0,
    key: "nitrogen",
    keyThresh: 35,
    keyLabel: "Nitrogen (N)",
    name: "Maize"
  }
};

// ============================================
// UTILITY FUNCTIONS
// ============================================

/**
 * Parse CSV text into JSON array
 * Expected headers: soil_id, nitrogen, phosphorus, potassium, ph_level
 */
function parseCSV(text) {
  const lines = text.trim().split('\n');
  if (lines.length < 2) {
    throw new Error("CSV file must contain at least headers and one data row.");
  }

  const headers = lines[0].split(',').map(h => h.trim().toLowerCase());

  // Validate required headers
  const required = ['soil_id', 'nitrogen', 'phosphorus', 'potassium', 'ph_level'];
  const missing = required.filter(h => !headers.includes(h));
  if (missing.length > 0) {
    throw new Error(`Missing required columns: ${missing.join(', ')}`);
  }

  return lines.slice(1)
    .filter(line => line.trim())
    .map(line => {
      const values = line.split(',').map(v => v.trim());
      let obj = {};
      headers.forEach((h, i) => {
        obj[h] = values[i];
      });
      return obj;
    });
}

/**
 * Generate farmer-friendly AI explanation based on recommendations
 */
function getAIExplanation(deficiencies, recommendations, crop) {
  if (recommendations.length === 0) {
    return `✅ Excellent news! Your soil has optimal nutrient levels for growing ${crop.toLowerCase()}. No fertilizer intervention is needed at this time.`;
  }

  let explanation = "Your soil has the following nutrient deficiencies: ";
  let explanations = [];

  deficiencies.forEach(deficiency => {
    if (deficiency.includes("Nitrogen")) {
      explanations.push("Nitrogen is critical for plant growth - it helps develop healthy leaves and green color");
    } else if (deficiency.includes("Phosphorus")) {
      explanations.push("Phosphorus strengthens root systems and helps seeds germinate properly");
    } else if (deficiency.includes("Potassium")) {
      explanations.push("Potassium improves disease resistance and fruit quality");
    } else if (deficiency.includes("pH")) {
      explanations.push("pH level affects nutrient availability - adjustment is needed for optimal growth");
    }
  });

  explanation += explanations.join("; ") + ". ";

  if (recommendations.length > 0) {
    explanation += "Recommended actions: " + recommendations.join("; ") + ".";
  }

  return explanation;
}

// ============================================
// CORE SCORING ALGORITHM
// ============================================

/**
 * Analyze soil data and calculate suitability score
 * Algorithm:
 * - Base Score: 100%
 * - pH Penalty: -20 pts if outside crop's ideal range
 * - Standard Deficiency: -15 pts for each nutrient below universal threshold
 * - Critical Crop Penalty: -10 pts (additional) if key nutrient below high demand threshold
 */
function analyzeSoil(soil, crop) {
  const cropSpec = cropSpecs[crop];
  if (!cropSpec) {
    throw new Error(`Unknown crop: ${crop}`);
  }

  let score = 100;
  let criticalDeficiencies = [];
  let deficiencyReasons = [];
  let fertilizerPlan = [];
  let overallHealth = "Optimal";

  // Parse nutrient values
  const nitrogen = parseFloat(soil.nitrogen) || 0;
  const phosphorus = parseFloat(soil.phosphorus) || 0;
  const potassium = parseFloat(soil.potassium) || 0;
  const ph = parseFloat(soil.ph_level) || 0;

  // ===== STANDARD DEFICIENCY CHECK (Universal Thresholds) =====
  if (nitrogen < universalThresholds.nitrogen.value) {
    score -= 15;
    criticalDeficiencies.push(universalThresholds.nitrogen.label);
    deficiencyReasons.push(`Nitrogen (${nitrogen} mg/kg) below threshold (${universalThresholds.nitrogen.value} mg/kg)`);
    if (!fertilizerPlan.includes(universalThresholds.nitrogen.fert)) {
      fertilizerPlan.push(universalThresholds.nitrogen.fert);
    }
  }

  if (phosphorus < universalThresholds.phosphorus.value) {
    score -= 15;
    criticalDeficiencies.push(universalThresholds.phosphorus.label);
    deficiencyReasons.push(`Phosphorus (${phosphorus} mg/kg) below threshold (${universalThresholds.phosphorus.value} mg/kg)`);
    if (!fertilizerPlan.includes(universalThresholds.phosphorus.fert)) {
      fertilizerPlan.push(universalThresholds.phosphorus.fert);
    }
  }

  if (potassium < universalThresholds.potassium.value) {
    score -= 15;
    criticalDeficiencies.push(universalThresholds.potassium.label);
    deficiencyReasons.push(`Potassium (${potassium} mg/kg) below threshold (${universalThresholds.potassium.value} mg/kg)`);
    if (!fertilizerPlan.includes(universalThresholds.potassium.fert)) {
      fertilizerPlan.push(universalThresholds.potassium.fert);
    }
  }

  // ===== pH PENALTY =====
  if (ph < cropSpec.phMin || ph > cropSpec.phMax) {
    score -= 20;
    deficiencyReasons.push(`pH (${ph}) outside ideal range (${cropSpec.phMin} - ${cropSpec.phMax})`);
  }

  // ===== CRITICAL CROP PENALTY (Key Nutrient) =====
  let keyNutrientValue = 0;
  if (cropSpec.key === "nitrogen") keyNutrientValue = nitrogen;
  else if (cropSpec.key === "phosphorus") keyNutrientValue = phosphorus;
  else if (cropSpec.key === "potassium") keyNutrientValue = potassium;

  if (keyNutrientValue < cropSpec.keyThresh) {
    score -= 10;
    if (!criticalDeficiencies.includes(cropSpec.keyLabel)) {
      criticalDeficiencies.push(cropSpec.keyLabel);
      deficiencyReasons.push(`${cropSpec.keyLabel} (${keyNutrientValue} mg/kg) critically low for ${crop} (threshold: ${cropSpec.keyThresh} mg/kg)`);
    }
  }

  // Ensure score doesn't go below 0
  score = Math.max(score, 0);

  // Determine overall health
  if (score >= 90) {
    overallHealth = "Optimal";
  } else if (score >= 75) {
    overallHealth = "Deficient";
  } else {
    overallHealth = "Critical";
  }

  // Build recommendation text
  const recommendationText = fertilizerPlan.length > 0
    ? fertilizerPlan.join('. ')
    : 'No fertilizer application needed. Soil nutrients are adequate.';

  // Get AI explanation
  const aiExplanation = getAIExplanation(criticalDeficiencies, fertilizerPlan, crop);

  // Return mandatory JSON schema
  return {
    soil_id: soil.soil_id,
    target_crop: crop,
    health_metrics: {
      overall_health: overallHealth,
      critical_deficiencies: criticalDeficiencies
    },
    recommendation: {
      fertilizer_plan: recommendationText,
      suitability_score: parseFloat(score.toFixed(1))
    },
    ai_explanation: aiExplanation,
    _metadata: {
      deficiency_details: deficiencyReasons
    }
  };
}

// ============================================
// UI RENDERING FUNCTIONS
// ============================================

/**
 * Create HTML card for a soil analysis result
 */
function createSoilCard(result) {
  const health = result.health_metrics.overall_health.toLowerCase();
  const score = result.recommendation.suitability_score;

  let deficienciesHTML = '';
  if (result.health_metrics.critical_deficiencies.length > 0) {
    deficienciesHTML = `
      <div class="deficiency-list">
        <strong>Critical Deficiencies:</strong>
        ${result.health_metrics.critical_deficiencies.map(d => `<span class="deficiency-item">${d}</span>`).join('')}
      </div>
    `;
  } else {
    deficienciesHTML = '<div class="deficiency-list"><strong>✅ No Critical Deficiencies</strong></div>';
  }

  return `
    <div class="soil-card ${health}">
      <h3>🌱 ${result.soil_id}</h3>
      <p><strong>Crop:</strong> ${result.target_crop}</p>
      <p><strong>Suitability Score:</strong> <strong>${score}%</strong></p>
      <p><strong>Overall Health:</strong> <span class="health-badge">${result.health_metrics.overall_health}</span></p>
      
      ${deficienciesHTML}
      
      <p><strong>💊 Fertilizer Plan:</strong></p>
      <p>${result.recommendation.fertilizer_plan || 'No intervention needed.'}</p>
      
      <div class="ai-box">
        <strong>🤖 AI Insight:</strong> ${result.ai_explanation}
      </div>
    </div>
  `;
}

/**
 * Display error message to user
 */
function showError(message) {
  alert(`❌ Error: ${message}`);
  console.error(message);
}

// ============================================
// EVENT LISTENERS & MAIN LOGIC
// ============================================

document.getElementById('process-btn').addEventListener('click', function() {
  const crop = document.getElementById('crop-select').value;
  const fileInput = document.getElementById('csv-upload');

  // Validation
  if (!crop) {
    showError("Please select a target crop.");
    return;
  }

  if (!fileInput.files.length) {
    showError("Please upload a CSV file.");
    return;
  }

  const reader = new FileReader();

  reader.onload = function(e) {
    try {
      // Parse CSV
      const csvData = parseCSV(e.target.result);

      if (csvData.length === 0) {
        showError("CSV file contains no data rows.");
        return;
      }

      // Analyze all soils
      const results = csvData.map(soil => analyzeSoil(soil, crop));

      // Render dashboard
      const dashboardHTML = results.map(result => createSoilCard(result)).join('');
      document.getElementById('dashboard').innerHTML = dashboardHTML;
      document.getElementById('results-section').style.display = 'block';

      // Display JSON output
      document.getElementById('json-output').textContent = JSON.stringify(results, null, 2);
      document.getElementById('json-section').style.display = 'block';

      // Scroll to results
      document.getElementById('results-section').scrollIntoView({ behavior: 'smooth' });

    } catch (error) {
      showError(error.message);
    }
  };

  reader.onerror = function() {
    showError("Failed to read the CSV file.");
  };

  reader.readAsText(fileInput.files[0]);
});

// ============================================
// COPY JSON TO CLIPBOARD
// ============================================

document.getElementById('copy-json-btn').addEventListener('click', function() {
  const jsonText = document.getElementById('json-output').textContent;
  navigator.clipboard.writeText(jsonText).then(() => {
    alert('✅ JSON copied to clipboard!');
  }).catch(() => {
    alert('❌ Failed to copy JSON.');
  });
});