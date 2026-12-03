subscription_financial = (
    subscriptions
    .merge(
        plans,
        on="plan_id",
        how="left"
    )
)

subscription_financial["mrr"] = np.where(
    subscription_financial["billing_cycle"] == "Annual",

    subscription_financial["annual_price"] / 12,

    subscription_financial["monthly_price"]
)

subscription_financial["arr"] = (
    subscription_financial["mrr"] * 12
)

print(
    subscription_financial[
        [
            "subscription_id",
            "plan_name",
            "billing_cycle",
            "mrr",
            "arr"
        ]
    ].head()
)


#MRR mensal
analysis_date = pd.Timestamp("2025-12-31")

months = pd.date_range(
    start="2023-01-31",
    end="2025-12-31",
    freq="ME"
)

mrr_results = []

for month_end in months:

    active = subscription_financial[
        (
            subscription_financial["start_date"]
            <= month_end
        )
        &
        (
            subscription_financial["end_date"].isna()
            |
            (
                subscription_financial["end_date"]
                > month_end
            )
        )
    ]

    mrr_results.append({

        "month": month_end,

        "active_subscriptions": len(active),

        "mrr": active["mrr"].sum(),

        "arr": active["mrr"].sum() * 12

    })

mrr_history = pd.DataFrame(mrr_results)

print(mrr_history)


#Receita perdida com cancelamentos
cancelled_financial = (
    subscription_financial[
        subscription_financial["status"] == "Cancelled"
    ]
    .copy()
)

cancelled_financial["lost_mrr"] = (
    cancelled_financial["mrr"]
)

lost_revenue = (
    cancelled_financial
    .groupby("plan_name")
    .agg(
        cancelled_subscriptions=(
            "subscription_id",
            "count"
        ),

        lost_mrr=(
            "lost_mrr",
            "sum"
        )
    )
    .reset_index()
)

lost_revenue["lost_arr_run_rate"] = (
    lost_revenue["lost_mrr"] * 12
)

print(lost_revenue)

#Customer Lifetime
AS_OF_DATE = pd.Timestamp("2025-12-31")

subscription_financial["observation_end"] = (
    subscription_financial["end_date"].fillna(
        AS_OF_DATE
    )
)

subscription_financial["lifetime_days"] = (
    subscription_financial["observation_end"]
    -
    subscription_financial["start_date"]
).dt.days

print(
    subscription_financial[
        [
            "subscription_id",
            "status",
            "lifetime_days"
        ]
    ].head()
)
#Análise de sobrevivência — Kaplan-Meier
from lifelines import KaplanMeierFitter

kmf = KaplanMeierFitter()

durations = subscription_financial[
    "lifetime_days"
]

events = (
    subscription_financial["status"] == "Cancelled"
).astype(int)

kmf.fit(
    durations=durations,
    event_observed=events,
    label="CloudFlow"
)

kmf.plot_survival_function()

plt.title(
    "Customer Lifetime - Kaplan Meier"
)

plt.xlabel("Days")

plt.ylabel("Survival Probability")

plt.grid()

plt.show()

print(
    "Median Lifetime:",
    kmf.median_survival_time_
)


#Cohort Retention Analysis
cohort_data = subscriptions.copy()

cohort_data["cohort_month"] = (
    cohort_data["start_date"]
    .dt.to_period("M")
)

cohort_data["end_month"] = (
    cohort_data["end_date"]
    .dt.to_period("M")
)

cohort_results = []

for cohort, group in cohort_data.groupby(
    "cohort_month"
):

    cohort_size = group[
        "subscription_id"
    ].nunique()

    max_period = (
        pd.Period("2025-12", freq="M") - cohort
    ).n

    for month_number in range(max_period + 1):

        current_period = cohort + month_number

        period_end = current_period.to_timestamp("M")

        active = group[
            (
                group["start_date"] <= period_end
            )
            &
            (
                group["end_date"].isna()
                |
                (
                    group["end_date"] > period_end
                )
            )
        ]

        active_count = active[
            "subscription_id"
        ].nunique()

        retention = (
            active_count / cohort_size
        )

        cohort_results.append({

            "cohort": str(cohort),

            "month_number": month_number,

            "cohort_size": cohort_size,

            "active_subscriptions": active_count,

            "retention_rate": retention

        })

cohort_df = pd.DataFrame(cohort_results)

cohort_matrix = cohort_df.pivot(
    index="cohort",
    columns="month_number",
    values="retention_rate"
)

print(cohort_matrix)

import seaborn as sns

plt.figure(figsize=(18, 12))

sns.heatmap(
    cohort_matrix,
    annot=False,
    cmap="RdYlGn",
    fmt=".0%"
)

plt.title(
    "CloudFlow - Cohort Retention Analysis"
)

plt.xlabel("Months Since Subscription")

plt.ylabel("Cohort")

plt.tight_layout()

plt.show()
