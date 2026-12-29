document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("settings-form");
  const providerSelect = document.getElementById("llm-provider");
  const apiKeyInput = document.getElementById("llm-api-key");
  const modelInput = document.getElementById("llm-model");
  const resetButton = document.getElementById("btn-reset-settings");
  const saveButton = document.getElementById("btn-save-settings");
  const alertBox = document.getElementById("settings-alert");

  function showAlert(msg, isError = false) {
    alertBox.textContent = msg;
    alertBox.className = `alert-box ${isError ? "alert-error" : "alert-success"}`;
    alertBox.style.display = "block";
    setTimeout(() => {
      alertBox.style.display = "none";
    }, 5000);
  }

  // The server never sends the saved key back, only whether there is one.
  let keyIsSaved = false;
  function showKeyState(saved) {
    keyIsSaved = saved;
    apiKeyInput.value = "";
    apiKeyInput.required = !saved;
    apiKeyInput.placeholder = saved
      ? "A key is saved. Leave empty to keep it."
      : "Paste the key of the provider";
  }

  // Both required: Save stays disabled so a blank model can never be stored.
  function updateSaveButtonState() {
    const hasKey = keyIsSaved || apiKeyInput.value.trim();
    saveButton.disabled = !hasKey || !modelInput.value.trim();
  }
  apiKeyInput.addEventListener("input", updateSaveButtonState);
  modelInput.addEventListener("input", updateSaveButtonState);

  // Load existing settings
  async function loadSettings() {
    try {
      const res = await fetch(`${window.CloudGraph.API_BASE}/api/v1/settings`);
      const data = await res.json();
      if (data.status === "success" && data.settings) {
        const settings = data.settings;
        if (settings.provider) providerSelect.value = settings.provider;
        showKeyState(Boolean(settings.has_key));
        if (settings.model) modelInput.value = settings.model;
      }
    } catch (err) {
      console.error("Failed to load settings from database:", err);
    } finally {
      updateSaveButtonState();
    }
  }
  loadSettings();

  // Handle Save
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    const newSettings = {
      provider: providerSelect.value,
      api_key: apiKeyInput.value.trim(),
      model: modelInput.value.trim(),
    };

    if (!newSettings.api_key && !keyIsSaved) {
      showAlert("Please provide an API Key.", true);
      return;
    }
    if (!newSettings.model) {
      showAlert("Please provide a Model Name.", true);
      return;
    }

    try {
      const res = await fetch(`${window.CloudGraph.API_BASE}/api/v1/settings`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(newSettings),
      });
      const data = await res.json();
      if (data.status === "success") {
        showKeyState(true);
        showAlert("LLM settings saved successfully!");
      } else {
        showAlert(data.detail || "Failed to save LLM settings.", true);
      }
    } catch (err) {
      console.error("Failed to save settings:", err);
      showAlert("Failed to save LLM settings.", true);
    }
  });

  // Handle Reset / Clear
  resetButton.addEventListener("click", async () => {
    try {
      const res = await fetch(`${window.CloudGraph.API_BASE}/api/v1/settings`, {
        method: "DELETE",
      });
      const data = await res.json();
      if (data.status === "success") {
        providerSelect.value = "openai";
        showKeyState(false);
        modelInput.value = "";
        updateSaveButtonState();
        showAlert("LLM credentials cleared successfully!");
      } else {
        showAlert("Failed to clear LLM settings.", true);
      }
    } catch (err) {
      console.error("Failed to clear settings:", err);
      showAlert("Failed to clear LLM settings.", true);
    }
  });
});
