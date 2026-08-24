import streamlit as st

# ============================================================
# PAGE CONFIGURATION
# ============================================================

st.set_page_config(
    page_title="LPBF Melt Pool Predictor",
    page_icon="🛰",
    layout="wide"
)

# ============================================================
# TITLE
# ============================================================

st.title("🛰 LPBF Melt Pool Prediction Dashboard")
st.markdown(
    "### Predict Melt Pool Depth and Width using DOE Regression Equations"
)
st.markdown("---")

# ============================================================
# INPUT PARAMETERS
# ============================================================

st.header("Input Process Parameters")

col1, col2 = st.columns(2)

with col1:
    LP = st.number_input(
        "Laser Power (W)",
        min_value=70.0,
        max_value=400.0,
        value=235.0,
        step=1.0
    )

    SS = st.number_input(
        "Scan Speed (mm/s)",
        min_value=70.0,
        max_value=1800.0,
        value=935.0,
        step=1.0
    )

with col2:
    HS = st.number_input(
        "Hatch Spacing (µm)",
        min_value=50.0,
        max_value=140.0,
        value=95.0,
        step=1.0
    )

    LT = st.number_input(
        "Layer Thickness (µm)",
        min_value=20.0,
        max_value=50.0,
        value=35.0,
        step=1.0
    )

st.markdown("---")

predict = st.button(
    "Predict Melt Pool Geometry",
    type="primary",
    use_container_width=True
)

# ============================================================
# PREDICTION & ANALYSIS
# ============================================================

if predict:

    # ========================================================
    # STEP 2 : MELT POOL PREDICTION
    # ========================================================

    # --------------------------------------------------------
    # Melt Pool Depth
    # --------------------------------------------------------

    MPD = (
        -68.369055120035
        + (0.044299749530411 * LP)
        - (0.034906870857876 * SS)
        + (5.495282032485 * HS)
        - (5.5007427740543 * LT)
        + (0.00013662637940095 * LP * SS)
        - (0.0015993265993266 * LP * HS)
        - (0.0003030303030303 * LP * LT)
        - (5.1380860629414e-05 * SS * HS)
        + (2.8901734104049e-05 * SS * LT)
        - (0.021111111111111 * HS * LT)
        + (0.00010084900037053 * LP**2)
        + (3.6695032043673e-06 * SS**2)
        - (0.019631795538228 * HS**2)
        + (0.10775828460039 * LT**2)
    )

    # --------------------------------------------------------
    # Melt Pool Width
    # --------------------------------------------------------

    MPW = (
        8.9343207317216
        + (0.046490272408144 * LP)
        - (0.02326031989158 * SS)
        + (3.9660186482682 * HS)
        - (3.8481453184108 * LT)
        + (4.3352601156069e-05 * LP * SS)
        - (0.00056397306397306 * LP * HS)
        - (0.0022979797979798 * LP * LT)
        + (0.00016538214515093 * SS * HS)
        - (0.0003131021194605 * SS * LT)
        - (0.0073148148148148 * HS * LT)
        + (0.00015369001014934 * LP**2)
        + (2.2509412627429e-06 * SS**2)
        - (0.016699155295647 * HS**2)
        + (0.083040935672515 * LT**2)
    )

    # ========================================================
    # PREDICTED MELT POOL GEOMETRY
    # ========================================================

    st.markdown("---")
    st.header("Predicted Melt Pool Geometry")

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "Melt Pool Depth",
            f"{MPD:.2f} µm"
        )

    with c2:
        st.metric(
            "Melt Pool Width",
            f"{MPW:.2f} µm"
        )

    # ========================================================
    # PREDICTION SUMMARY
    # ========================================================

    st.markdown("---")
    st.header("Prediction Summary")

    st.table({
        "Parameter": [
            "Laser Power (W)",
            "Scan Speed (mm/s)",
            "Hatch Spacing (µm)",
            "Layer Thickness (µm)",
            "Predicted Melt Pool Depth (µm)",
            "Predicted Melt Pool Width (µm)"
        ],
        "Value": [
            LP,
            SS,
            HS,
            LT,
            round(MPD, 2),
            round(MPW, 2)
        ]
    })

    # ========================================================
    # STEP 3 : DEFECT PREDICTION
    # ========================================================

    st.markdown("---")
    st.header("Step 3 : Defect Prediction")

    depth_ratio = MPD / LT
    width_ratio = MPW / MPD

    c1, c2 = st.columns(2)

    with c1:
        st.metric(
            "MPD / PT Ratio",
            f"{depth_ratio:.2f}"
        )

    with c2:
        st.metric(
            "MPW / MPD Ratio",
            f"{width_ratio:.2f}"
        )

    # ========================================================
    # STEP 4 : DEFECT RISK ESTIMATION
    # ========================================================

    st.markdown("---")
    st.header("Step 4 : Defect Risk Analysis")

    # --------------------------------------------------------
    # Lack of Fusion Risk
    # --------------------------------------------------------

    if depth_ratio >= 1.5:
        lof_risk = 0
    else:
        lof_risk = ((1.5 - depth_ratio) / 1.5) * 100

    lof_risk = max(0, min(100, lof_risk))

    # --------------------------------------------------------
    # Keyhole Risk
    # --------------------------------------------------------

    if width_ratio >= 1.5:
        keyhole_risk = 0
    else:
        keyhole_risk = ((1.5 - width_ratio) / 1.5) * 100

    keyhole_risk = max(0, min(100, keyhole_risk))

    # --------------------------------------------------------
    # Build Health
    # --------------------------------------------------------

    overall_risk = max(lof_risk, keyhole_risk)
    build_health = 100 - overall_risk

    r1, r2, r3 = st.columns(3)

    with r1:
        st.metric(
            "LoF Risk",
            f"{lof_risk:.1f}%"
        )

    with r2:
        st.metric(
            "Keyhole Risk",
            f"{keyhole_risk:.1f}%"
        )

    with r3:
        st.metric(
            "Build Health",
            f"{build_health:.1f}%"
        )

    # ========================================================
    # STEP 5 : DIGITAL TWIN DECISION
    # ========================================================

    st.markdown("---")
    st.header("Step 5 : Digital Twin Decision")

    if lof_risk > keyhole_risk and lof_risk > 0:

        st.error(
            f"""
            ❌ **Lack of Fusion Predicted**

            Estimated Risk: **{lof_risk:.1f}%**

            **Current process condition may result in
            insufficient melting and bonding.**

            """
        )

    elif keyhole_risk > lof_risk and keyhole_risk > 0:

        st.warning(
            f"""
            🔥 **Keyhole Defect Predicted**

            Estimated Risk: **{keyhole_risk:.1f}%**

            **Current process condition may result in
            excessive energy input and an unstable melt pool.**

            """
        )

    else:

        st.success(
            f"""
            ✅ **Stable Melt Pool**

            No significant defect predicted.

            Build Health: **{build_health:.1f}%**
            """
        )

    # ========================================================
    # STEP 6 : CLOSED-LOOP PARAMETER CORRECTION
    # ========================================================

    st.markdown("---")
    st.header("Step 6 : Closed-Loop Parameter Correction")

    # --------------------------------------------------------
    # VALIDATED DEFECT-FREE PROCESS PARAMETERS
    #
    # IMPORTANT:
    # The iteration numbers are NOT displayed to the user.
    # These are the seven defect-free combinations supplied
    # from your DOE dataset.
    # --------------------------------------------------------

    defect_free_parameters = [
        {
            "LP": 70,
            "SS": 70,
            "HS": 50,
            "LT": 50
        },
        {
            "LP": 70,
            "SS": 1800,
            "HS": 140,
            "LT": 50
        },
        {
            "LP": 400,
            "SS": 70,
            "HS": 50,
            "LT": 20
        },
        {
            "LP": 70,
            "SS": 70,
            "HS": 50,
            "LT": 20
        },
        {
            "LP": 235,
            "SS": 935,
            "HS": 50,
            "LT": 35
        },
        {
            "LP": 400,
            "SS": 70,
            "HS": 140,
            "LT": 50
        },
        {
            "LP": 400,
            "SS": 70,
            "HS": 50,
            "LT": 50
        }
    ]

    # ========================================================
    # IF DEFECT IS PREDICTED
    # ========================================================

    if overall_risk > 0:

        st.error(
            """
            ⚠️ **Defect Detected**

            The current process parameters are predicted to
            produce an undesirable melt pool condition.

            The Digital Twin is initiating closed-loop
            parameter correction.
            """
        )

        # ----------------------------------------------------
        # NORMALIZED DISTANCE
        # ----------------------------------------------------

        parameter_ranges = {
            "LP": 400 - 70,
            "SS": 1800 - 70,
            "HS": 140 - 50,
            "LT": 50 - 20
        }

        best_parameter_set = None
        minimum_distance = float("inf")

        for params in defect_free_parameters:

            distance = (
                ((LP - params["LP"]) / parameter_ranges["LP"]) ** 2
                + ((SS - params["SS"]) / parameter_ranges["SS"]) ** 2
                + ((HS - params["HS"]) / parameter_ranges["HS"]) ** 2
                + ((LT - params["LT"]) / parameter_ranges["LT"]) ** 2
            ) ** 0.5

            if distance < minimum_distance:
                minimum_distance = distance
                best_parameter_set = params

        # ----------------------------------------------------
        # RECOMMENDED PARAMETERS
        # ----------------------------------------------------

        st.markdown("### 🔄 Recommended Process Parameters")

        st.success(
            "The Digital Twin recommends the following "
            "validated defect-free process condition:"
        )

        rc1, rc2 = st.columns(2)

        with rc1:

            st.metric(
                "Laser Power",
                f"{best_parameter_set['LP']} W"
            )

            st.metric(
                "Scan Speed",
                f"{best_parameter_set['SS']} mm/s"
            )

        with rc2:

            st.metric(
                "Hatch Spacing",
                f"{best_parameter_set['HS']} µm"
            )

            st.metric(
                "Layer Thickness",
                f"{best_parameter_set['LT']} µm"
            )

        st.success(
            """
            ✅ **Defect-Free Condition Recommended**

            The recommended parameters correspond to a
            validated defect-free process condition.
            """
        )

        # ----------------------------------------------------
        # CLOSED-LOOP FLOW
        # ----------------------------------------------------

        st.markdown("### Closed-Loop Action")

        st.info(
            """
            **Current Parameters**
            ↓
            **Melt Pool Prediction**
            ↓
            **Defect Detected**
            ↓
            **Parameter Correction**
            ↓
            **Defect-Free Parameters Recommended**
            """
        )

    # ========================================================
    # IF NO DEFECT IS PREDICTED
    # ========================================================

    else:

        st.success(
            """
            ✅ **No Parameter Correction Required**

            The current process parameters are predicted to
            produce a stable melt pool.
            """
        )

        st.info(
            """
            **Closed-Loop Decision:**
            Maintain the current process parameters.
            """
        )

# ============================================================
# INITIAL STATE
# ============================================================

else:

    st.info(
        "Enter the process parameters and click "
        "'Predict Melt Pool Geometry'."
    )
