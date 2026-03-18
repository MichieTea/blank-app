import streamlit as st
from scholarly import scholarly
import urllib.parse
import time

# --- DIETARY INTELLIGENCE DATABASE ---
CONDITION_GUIDE = {
    "None": {"avoid": "Artificial colors/flavors, generic 'meat' meal", "seek": "High-quality whole proteins", "diet_type": "maintenance"},
    "UTI": {"avoid": "High Magnesium/Phosphorus, high starchy carbs", "seek": "High moisture (wet food), pH acidifiers (cranberry)", "diet_type": "urinary care"},
    "Diabetes": {"avoid": "Simple sugars, corn syrup, high-glycemic starches", "seek": "High fiber, complex carbohydrates", "diet_type": "glycemic control"},
    "Kidney Issues": {"avoid": "Excessive salt, high phosphorus", "seek": "High-quality lean protein, Omega-3 fatty acids", "diet_type": "renal support"},
    "Arthritis": {"avoid": "Inflammatory vegetable oils (corn/soy)", "seek": "Glucosamine, Chondroitin, EPA/DHA", "diet_type": "joint support"},
    "Sensitive Stomach": {"avoid": "Dairy, soy, wheat gluten, carrageenan", "seek": "Prebiotics, novel proteins (venison/lamb)", "diet_type": "digestive support"},
    "Dental Disease": {"avoid": "Soft sticky treats, high-sugar fillers", "seek": "VOHC approved textures, mechanical-scrubbing kibble", "diet_type": "dental health"}
}

BRAND_DETAILS = {
    "1. Purina ONE Plus (Beef & Rice)": {"ingredients": "Real beef, rice, corn, soybean meal, liver meal.", "pros": ["Cost-effective", "Vet-recommended base"], "cons": ["High grain content"]},
    "2. Iams ProActive Health (Chicken & Whole Grains)": {"ingredients": "Chicken, ground corn, beet pulp, dried egg.", "pros": ["Good fiber sources", "Affordable"], "cons": ["Corn-heavy formula"]},
    "3. Rachael Ray Nutrish (Real Chicken & Veggies)": {"ingredients": "Chicken, brown rice, peas, chicken fat.", "pros": ["No artificial flavors", "Simple ingredients"], "cons": ["High pea protein content"]},
    "1. Hill's Science Diet (Savory Chicken Stew)": {"ingredients": "Chicken, whole grain wheat, barley, pork liver.", "pros": ["Clinical research backing", "High quality control"], "cons": ["Lower meat-to-grain ratio"]},
    "2. Purina Pro Plan (Salmon & Rice Formula)": {"ingredients": "Salmon, rice, corn gluten, poultry by-product.", "pros": ["Scientific feeding trials", "Targeted formulas"], "cons": ["Contains by-products"]},
    "3. Royal Canin (Health Nutrition - Mixed Protein)": {"ingredients": "Chicken by-product, brown rice, corn, chicken fat.", "pros": ["Species-specific kibble", "Highly palatable"], "cons": ["Relies on by-products"]},
    "1. Orijen (Regional Red - Beef, Wild Boar & Lamb)": {"ingredients": "Fresh beef, wild boar, goat, lamb, liver.", "pros": ["85% animal ingredients", "Low glycemic index"], "cons": ["Not for renal-compromised pets"]},
    "2. Acana (Grasslands - Lamb & Duck)": {"ingredients": "Fresh lamb, duck, eggs, lentils, pinto beans.", "pros": ["Fresh/raw ingredient focus", "Grain-free"], "cons": ["Legume-rich"]},
    "3. Wellness CORE (Ocean - Whitefish, Herring & Salmon)": {"ingredients": "Whitefish, herring, salmon meal, peas.", "pros": ["Grain-free", "Rich in Omega-3"], "cons": ["High ash content"]}
}

BUDGET_MAP = {
    "Low ($10-$45)": ["1. Purina ONE Plus (Beef & Rice)", "2. Iams ProActive Health (Chicken & Whole Grains)", "3. Rachael Ray Nutrish (Real Chicken & Veggies)"],
    "Medium ($50-$90)": ["1. Hill's Science Diet (Savory Chicken Stew)", "2. Purina Pro Plan (Salmon & Rice Formula)", "3. Royal Canin (Health Nutrition - Mixed Protein)"],
    "High ($90-$150)": ["1. Orijen (Regional Red - Beef, Wild Boar & Lamb)", "2. Acana (Grasslands - Lamb & Duck)", "3. Wellness CORE (Ocean - Whitefish, Herring & Salmon)"]
}

@st.cache_data(ttl=3600)
def get_veterinary_research(query):
    try:
        search_query = scholarly.search_pubs(query)
        article = next(search_query)
        return {
            "title": article['bib'].get('title', 'Nutritional Study'),
            "author": article['bib'].get('author', ['Unknown Specialist'])[0],
            "url": article.get('pub_url', '#')
        }
    except:
        return None

st.set_page_config(page_title="Pet Nutrition Verifier", layout="wide")
st.title("Professional Pet Nutrition Verifier")

with st.sidebar:
    st.header("Pet Profile")
    pet_name = st.text_input("Pet Name", "Cookie")
    pet_gender = st.radio("Gender", ["Male", "Female"])
    pet_type = st.selectbox("Species", ["Dog", "Cat"])
    breed = st.text_input("Breed Name", "Siamese")
    age_months = st.number_input("Age (Months)", 1, 300, 24)
    weight_lbs = st.number_input("Weight (lbs)", 1.0, 200.0, 10.0)
    
    st.header("Health & Preferences")
    health_conditions = st.multiselect("Conditions", list(CONDITION_GUIDE.keys()), default=["None"])
    # SEAFOOD added to allergy list below
    allergy_list = st.multiselect("Allergies", ["Beef", "Chicken", "Seafood", "Fish", "Wheat", "Soy", "Dairy"], default=[])
    food_style = st.radio("Texture", ["Dry", "Wet", "Fresh", "Mix of Wet and Dry", "Mix of All"])
    flavor = st.selectbox("Flavor", ["Any", "Seafood", "Poultry", "Salmon", "Turkey", "Beef", "Lamb"])
    budget = st.select_slider("Monthly Budget", options=["Low ($10-$45)", "Medium ($50-$90)", "High ($90-$150)"])

if st.button("Generate Professional Verification Report"):
    life_stage = "Puppy/Kitten" if age_months < 12 else "Adult"
    primary_condition = health_conditions[0]
    
    species_lock = "cat -dog" if pet_type == "Cat" else "dog -cat"
    search_query = f"{species_lock} {primary_condition} nutrition site:vet.cornell.edu OR site:vetmed.ucdavis.edu"
    research = get_veterinary_research(search_query)

    condition_text = ", ".join(health_conditions) if "None" not in health_conditions else "healthy"
    diet_focus = CONDITION_GUIDE[primary_condition]["diet_type"]
    
    st.markdown(f"### **Status for {pet_name}**")
    st.write(f"For a {age_months} month {life_stage.lower()} {pet_gender.lower()} {breed} {pet_type.lower()} that has {condition_text}, they need a **{diet_focus}** focused diet for optimized nutrition.")
    
    col_info, col_res = st.columns(2)
    with col_info:
        st.markdown("**Nutritional Focus Points:**")
        st.write(f"* **Ingredients to Avoid:** {CONDITION_GUIDE[primary_condition]['avoid']}")
        st.write(f"* **Ingredients to Seek:** {CONDITION_GUIDE[primary_condition]['seek']}")

    with col_res:
        st.markdown("**Certified Veterinary Resources:**")
        if research:
            st.write(f"* **Specialist Article:** [{research['title']}]({research['url']}) by Dr. {research['author']}")
        vet_link = f"https://www.google.com/search?q=site:vcahealth.com+OR+site:aaha.org+{pet_type}+{primary_condition}+diet"
        st.write(f"* **VCA/AAHA Resource Hub:** [Access Certified Articles]({vet_link})")

    st.divider()
    
    st.subheader(f"Top 3 Numbered Brands for {budget}")
    
    for brand in BUDGET_MAP[budget]:
        details = BRAND_DETAILS.get(brand)
        
        # Cross-reference ingredients with seafood/fish allergies
        is_seafood_allergy = "Seafood" in allergy_list or "Fish" in allergy_list
        contains_fish = any(word in details['ingredients'].lower() for word in ["fish", "salmon", "herring", "ocean", "whitefish"])
        
        # General allergy check for others (Beef, Chicken, etc.)
        other_allergies = [a for a in allergy_list if a != "Seafood" and a.lower() in details['ingredients'].lower()]
        
        warning_msg = []
        if is_seafood_allergy and contains_fish:
            warning_msg.append("SEAFOOD/FISH")
        if other_allergies:
            warning_msg.extend([a.upper() for a in other_allergies])

        header = f"{brand}"
        if warning_msg:
            header += f" ⚠️ CONTAINS: {', '.join(warning_msg)}"

        with st.expander(header):
            if warning_msg:
                st.error(f"Potential Allergen Match: This formula contains ingredients ({', '.join(warning_msg)}) that match your pet's restrictions.")
            
            st.write(f"**Main Ingredients:** {details['ingredients']}")
            c_pro, c_con = st.columns(2)
            with c_pro:
                st.write("**Pros:**")
                for p in details['pros']: st.write(f"• {p}")
            with c_con:
                st.write("**Cons:**")
                for c in details['cons']: st.write(f"• {c}")