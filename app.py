import streamlit as st
import pandas as pd

# Page configuration
st.set_page_config(
    page_title="QuoteCompass",
    page_icon="📊",
    layout="wide"
)

# Application heading
st.title("📊 QuoteCompass")
st.caption(
    "A decision-support platform for evaluating "
    "and comparing supplier quotations."
)

st.divider()

# Sample supplier data
st.subheader("1. Supplier Quotations")

sample_data = pd.DataFrame({
    "Supplier": ["Vendor A", "Vendor B", "Vendor C"],
    "Price": [45000, 42000, 48000],
    "Delivery_Days": [7, 18, 5],
    "Warranty_Years": [2, 1, 3],
    "Payment_Days": [30, 0, 45]
})

# Editable quotation table
quotations = st.data_editor(
    sample_data,
    num_rows="dynamic",
    use_container_width=True,
    key="quotation_table",
    column_config={
        "Supplier": st.column_config.TextColumn(
            "Supplier Name",
            required=True
        ),
        "Price": st.column_config.NumberColumn(
            "Price (₹)", min_value=1
        ),
        "Delivery_Days": st.column_config.NumberColumn(
            "Delivery (Days)", min_value=1
        ),
        "Warranty_Years": st.column_config.NumberColumn(
            "Warranty (Years)", min_value=0
        ),
        "Payment_Days": st.column_config.NumberColumn(
            "Payment Period (Days)", min_value=0
        )
    }
)

st.divider()

# Weight configuration
st.subheader("2. Evaluation Weights")
st.write("Adjust the importance of each evaluation criterion.")

col1, col2, col3, col4 = st.columns(4)

with col1:
    price_weight = st.slider("Price (%)", 0, 100, 40)

with col2:
    delivery_weight = st.slider("Delivery (%)", 0, 100, 25)

with col3:
    warranty_weight = st.slider("Warranty (%)", 0, 100, 20)

with col4:
    payment_weight = st.slider("Payment Terms (%)", 0, 100, 15)

total_weight = (
    price_weight + delivery_weight +
    warranty_weight + payment_weight
)

st.write(f"Total Weight: **{total_weight}%**")

st.divider()

# Comparison function
if st.button("Compare Suppliers", type="primary"):

    if total_weight != 100:
        st.error("The evaluation weights must add up to 100%.")

    elif quotations.empty or len(quotations) < 2:
        st.error("Please enter at least two suppliers.")

    elif quotations["Supplier"].isna().any() or (
        quotations["Supplier"].astype(str).str.strip() == ""
    ).any():
        st.error("Every supplier must have a name.")

    elif quotations.isnull().any().any():
        st.error("Please fill in all quotation details.")

    else:
        results = quotations.copy()

        # Calculate individual scores
        results["Price_Score"] = (
            results["Price"].min() / results["Price"]
        ) * 100

        results["Delivery_Score"] = (
            results["Delivery_Days"].min() /
            results["Delivery_Days"]
        ) * 100

        if results["Warranty_Years"].max() == 0:
            results["Warranty_Score"] = 100
        else:
            results["Warranty_Score"] = (
                results["Warranty_Years"] /
                results["Warranty_Years"].max()
            ) * 100

        if results["Payment_Days"].max() == 0:
            results["Payment_Score"] = 100
        else:
            results["Payment_Score"] = (
                results["Payment_Days"] /
                results["Payment_Days"].max()
            ) * 100

        # Calculate weighted overall score
        results["Overall_Score"] = (
            results["Price_Score"] * price_weight / 100 +
            results["Delivery_Score"] * delivery_weight / 100 +
            results["Warranty_Score"] * warranty_weight / 100 +
            results["Payment_Score"] * payment_weight / 100
        )

        # Rank suppliers
        results = results.sort_values(
            by="Overall_Score",
            ascending=False
        ).reset_index(drop=True)

        results.insert(0, "Rank", range(1, len(results) + 1))

        # Display results
        st.subheader("3. Supplier Comparison Results")

        winner = results.iloc[0]

        st.success(
            f"Highest-scoring supplier: {winner['Supplier']} "
            f"({winner['Overall_Score']:.2f}/100)"
        )

        st.dataframe(
            results.round(2),
            use_container_width=True,
            hide_index=True
        )

        # Download comparison report
        csv = results.to_csv(index=False).encode("utf-8")

        st.download_button(
            label="Download Comparison Report",
            data=csv,
            file_name="quote_compass_report.csv",
            mime="text/csv"
        )

        st.caption(
            "The ranking is based on the selected weights and "
            "scoring rules. It supports purchasing decisions "
            "but does not automatically select a supplier."
        )
