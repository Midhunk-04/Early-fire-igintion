import torch
import torch.nn as nn
import numpy as np

class DenoisingNet(nn.Module):
    def __init__(self, input_dim=5, hidden_dim=128):
        super(DenoisingNet, self).__init__()
        self.time_embed = nn.Sequential(
            nn.Linear(1, hidden_dim // 4),
            nn.ReLU(),
            nn.Linear(hidden_dim // 4, hidden_dim // 4)
        )
        self.input_layer = nn.Linear(input_dim, hidden_dim)
        self.middle_layers = nn.Sequential(
            nn.ReLU(),
            nn.Linear(hidden_dim + hidden_dim // 4, hidden_dim),
            nn.ReLU(),
            nn.Linear(hidden_dim, hidden_dim),
            nn.ReLU()
        )
        self.output_layer = nn.Linear(hidden_dim, input_dim)

    def forward(self, x, t):
        # x shape: (Batch, Seq, Features) -> Actually we apply it step-wise for simple TDM
        t_emb = self.time_embed(t)
        x_emb = self.input_layer(x)
        h = torch.cat([x_emb, t_emb], dim=-1)
        h = self.middle_layers(h)
        return self.output_layer(h)

class TemporalDiffusionModel:
    """
    PyTorch-Only Temporal Diffusion Model.
    Input Tensor Shape: [1, 14, 5]
    """
    def __init__(self, feature_dim=5):
        self.feature_dim = feature_dim
        self.model = DenoisingNet(input_dim=feature_dim)
        self.model.eval()

    def predict_risk(self, data_list):
        """
        data_list: List of 14 lists, each [LST, NDVI, Hum, Wind, Rain]
        Returns: float probability [0, 1]
        """
        # FINAL RULE: Check for NumPy
        for item in data_list:
            if isinstance(item, np.ndarray):
                raise TypeError("MANDATORY SHIELD: NumPy array found in model input chain. Raise error.")

        # 1. Convert to Tensor [1, 14, 5]
        # data_list already carefully checked
        x_0 = torch.tensor([data_list], dtype=torch.float32) # [1, 14, 5]
        
        # 2. Simplified Diffusion Inference
        with torch.no_grad():
            # Add noise to the latest state (14th day)
            latest_state = x_0[:, -1, :] # [1, 5]
            noise = torch.randn_like(latest_state)
            t = torch.tensor([[50.0]], dtype=torch.float32)
            
            # Forward process approximation
            alpha_bar = 0.5
            x_t = torch.sqrt(torch.tensor(alpha_bar)) * latest_state + torch.sqrt(torch.tensor(1 - alpha_bar)) * noise
            
            # Predict noise
            pred_noise = self.model(x_t, t)
            
            # Anomaly / Reconstruction Error
            recon_error = torch.mean((noise - pred_noise)**2).item()
            
            # 3. Scientific Heuristics (Physics-Based)
            # Features: [LST, NDVI, Hum, Wind, Rain]
            cur = data_list[-1]
            lst, ndvi, hum, wind, rain = cur[0], cur[1], cur[2], cur[3], cur[4]
            
            # --- THERMAL SCORE ---
            # Risk starts rising sharply after 28C. 
            # In South India, base temps are high, so we shift threshold.
            s_lst = max(0, min(1, (lst - 22) / 18)) 
            
            # --- FUEL SCORE (NDVI Intelligence) ---
            # NDVI < 0.0 usually means water or cloud shadow.
            # NDVI 0.0 - 0.4 is the danger zone for dry/cured vegetation in South India.
            if ndvi < 0.0:
                s_ndvi = 0.05 
                fuel_gate = 0.1 # Water/Shadow - No fire
            elif 0.0 <= ndvi < 0.1:
                # Could be bare soil OR very dry grass. 
                # If it's hot, assume it's dry fuel.
                s_ndvi = 0.7 if lst > 28 else 0.4
                fuel_gate = 0.8 if lst > 25 else 0.5
            elif 0.1 <= ndvi < 0.35:
                s_ndvi = 1.0 # Optimal dry/cured fuel
                fuel_gate = 1.0
            elif 0.35 <= ndvi <= 0.6:
                # Mixed vegetation, some moisture
                s_ndvi = 0.6
                fuel_gate = 0.9
            else:
                # Very lush (NDVI > 0.6). High biomass but high moisture content.
                s_ndvi = 0.3
                fuel_gate = 0.7 

            # --- ATMOSPHERIC & TRIGGER ---
            # Humidity below 45% is critical.
            s_hum = max(0, (80 - hum) / 55) 
            s_wind = min(1, wind / 15)      # Spread potential
            s_rain = max(0, (5 - rain) / 5)   # Soil moisture
            
            # THERMAL GATING
            thermal_gate = 1.0 / (1.0 + np.exp(-(lst - 24) / 4)) 
            
            # Weighted aggregation
            physical_score = (0.40 * s_lst + 0.20 * s_ndvi + 0.25 * s_hum + 0.10 * s_wind + 0.05 * s_rain)
            physical_score *= (thermal_gate * fuel_gate)
            
            # Final probability
            recon_weight = 0.20 * (0.4 + 0.6 * physical_score) 
            recon_term = recon_weight * min(1.0, recon_error * 20)
            
            prob = (1.0 - recon_weight) * physical_score + recon_term
            
            # BOOST for Extreme Conditions
            if lst > 32 and hum < 40:
                prob = max(prob, 0.65) # High
            elif lst > 28 and hum < 50:
                prob = max(prob, 0.45) # Moderate
            
            return float(max(0.01, min(0.99, prob)))

def get_risk_level(prob):
    p = float(prob) * 100
    if p <= 25: return "Low"
    if p <= 50: return "Moderate"
    if p <= 75: return "High"
    return "Extreme"
