// Every symptom the model knows, by where a person would point to it. The keys are the model's own names.
export const GROUPS = [
  ["General", ["fatigue", "lethargy", "malaise", "high_fever", "mild_fever", "chills", "shivering", "sweating", "dehydration", "restlessness", "loss_of_appetite", "increased_appetite", "excessive_hunger", "weight_loss", "weight_gain", "obesity", "swelled_lymph_nodes", "enlarged_thyroid", "irregular_sugar_level", "fluid_overload", "toxic_look_(typhos)"]],
  ["Head and mind", ["headache", "dizziness", "spinning_movements", "loss_of_balance", "unsteadiness", "lack_of_concentration", "altered_sensorium", "slurred_speech", "coma", "anxiety", "depression", "irritability", "mood_swings"]],
  ["Eyes, nose and throat", ["blurred_and_distorted_vision", "visual_disturbances", "redness_of_eyes", "watering_from_eyes", "pain_behind_the_eyes", "puffy_face_and_eyes", "sunken_eyes", "yellowing_of_eyes", "runny_nose", "congestion", "continuous_sneezing", "sinus_pressure", "loss_of_smell", "red_sore_around_nose", "throat_irritation", "patches_in_throat", "ulcers_on_tongue", "drying_and_tingling_lips"]],
  ["Chest and breathing", ["cough", "phlegm", "mucoid_sputum", "rusty_sputum", "blood_in_sputum", "breathlessness", "chest_pain", "fast_heart_rate", "palpitations"]],
  ["Stomach and digestion", ["nausea", "vomiting", "stomach_pain", "abdominal_pain", "belly_pain", "acidity", "indigestion", "passage_of_gases", "constipation", "diarrhoea", "distention_of_abdomen", "swelling_of_stomach", "stomach_bleeding", "bloody_stool", "pain_during_bowel_movements", "pain_in_anal_region", "irritation_in_anus", "acute_liver_failure"]],
  ["Urine and periods", ["burning_micturition", "continuous_feel_of_urine", "bladder_discomfort", "polyuria", "spotting__urination", "dark_urine", "yellow_urine", "foul_smell_of_urine", "abnormal_menstruation"]],
  ["Muscles and joints", ["joint_pain", "swelling_joints", "movement_stiffness", "muscle_pain", "muscle_weakness", "muscle_wasting", "cramps", "back_pain", "neck_pain", "stiff_neck", "knee_pain", "hip_joint_pain", "painful_walking", "weakness_in_limbs", "weakness_of_one_body_side"]],
  ["Legs and circulation", ["swollen_legs", "swollen_extremeties", "swollen_blood_vessels", "prominent_veins_on_calf", "cold_hands_and_feets", "bruising"]],
  ["Skin and nails", ["itching", "internal_itching", "skin_rash", "red_spots_over_body", "dischromic__patches", "nodal_skin_eruptions", "blister", "pus_filled_pimples", "blackheads", "scurring", "skin_peeling", "silver_like_dusting", "yellow_crust_ooze", "yellowish_skin", "brittle_nails", "small_dents_in_nails", "inflammatory_nails"]],
  ["History and exposure", ["family_history", "history_of_alcohol_consumption", "receiving_blood_transfusion", "receiving_unsterile_injections", "extra_marital_contacts"]],
];

const LABELS = {
  acute_liver_failure: "Acute liver failure (diagnosed)", altered_sensorium: "Confusion", burning_micturition: "Burning when urinating",
  cold_hands_and_feets: "Cold hands and feet", continuous_feel_of_urine: "Constant urge to urinate", dischromic__patches: "Discoloured skin patches",
  distention_of_abdomen: "Bloated abdomen", extra_marital_contacts: "Extramarital contact", family_history: "Family history of the illness",
  foul_smell_of_urine: "Strong-smelling urine", high_fever: "High fever", history_of_alcohol_consumption: "Regular alcohol use",
  inflammatory_nails: "Inflamed nails", mucoid_sputum: "Mucus when coughing", nodal_skin_eruptions: "Lumps on the skin",
  pain_in_anal_region: "Anal pain", irritation_in_anus: "Anal itching", passage_of_gases: "Passing gas", polyuria: "Urinating a lot",
  receiving_unsterile_injections: "Unsterile injection", receiving_blood_transfusion: "Blood transfusion", rusty_sputum: "Rust-coloured mucus",
  scurring: "Scarring", silver_like_dusting: "Silvery scales on skin", spinning_movements: "Room spinning", spotting__urination: "Spotting when urinating",
  swelled_lymph_nodes: "Swollen lymph nodes", swelling_joints: "Swollen joints", swelling_of_stomach: "Swollen stomach", swollen_extremeties: "Swollen hands or feet",
  "toxic_look_(typhos)": "Looking very unwell", watering_from_eyes: "Watery eyes", weakness_of_one_body_side: "Weakness on one side of the body",
  yellow_crust_ooze: "Yellow crust or ooze", blood_in_sputum: "Coughing up blood", malaise: "Feeling unwell",
};

export const label = (key) => LABELS[key] || (key[0].toUpperCase() + key.slice(1)).replace(/_+/g, " ");

// signs that should not wait for a website
export const URGENT = ["chest_pain", "coma", "slurred_speech", "weakness_of_one_body_side", "altered_sensorium", "blood_in_sputum", "stomach_bleeding", "breathlessness", "acute_liver_failure"];
export const URGENT_RESULTS = ["Heart attack", "Paralysis (brain hemorrhage)"];
