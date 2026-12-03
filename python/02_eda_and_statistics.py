#Indicadores gerais da CloudFlow
import pandas as pd
import numpy as np

base = (
    subscriptions
    .merge(
        customers,
        on="customer_id",
        how="left"
    )
    .merge(
        plans,
        on="plan_id",
        how="left"
    )
)

base["churn"] = np.where(
    base["status"] == "Cancelled",
    1,
    0
)

total_customers = customers[
    "customer_id"
].nunique()

total_subscriptions = subscriptions[
    "subscription_id"
].nunique()

cancelled = (
    base["churn"] == 1
).sum()

active = (
    base["churn"] == 0
).sum()

subscription_churn = (
    cancelled / total_subscriptions
)

print("TOTAL CUSTOMERS:", total_customers)

print("TOTAL SUBSCRIPTIONS:", total_subscriptions)

print("CANCELLED:", cancelled)

print("ACTIVE:", active)

print(
    "SUBSCRIPTION CHURN:",
    f"{subscription_churn:.2%}"
)

#Distribuição dos cancelamentos
cancellations["year"] = (
    cancellations["cancellation_date"].dt.year
)

cancellations["month"] = (
    cancellations["cancellation_date"].dt.month
)

cancellations["year_month"] = (
    cancellations["cancellation_date"].dt.to_period("M")
)

monthly_cancellations = (
    cancellations
    .groupby("year_month")
    .size()
    .reset_index(name="cancellations")
)

print(monthly_cancellations)

import matplotlib.pyplot as plt

plt.figure(figsize=(15, 6))

plt.plot(
    monthly_cancellations["year_month"].astype(str),
    monthly_cancellations["cancellations"],
    marker="o"
)

plt.title("CloudFlow - Monthly Cancellations")

plt.xlabel("Month")

plt.ylabel("Cancellations")

plt.xticks(rotation=90)

plt.grid()

plt.tight_layout()

plt.show()

#Análise de churn por plano
churn_plan = (
    base
    .groupby("plan_name")
    .agg(
        total_subscriptions=(
            "subscription_id",
            "count"
        ),

        cancelled=(
            "churn",
            "sum"
        )
    )
    .reset_index()
)

churn_plan["churn_rate"] = (
    churn_plan["cancelled"]
    /
    churn_plan["total_subscriptions"]
)

churn_plan = churn_plan.sort_values(
    "churn_rate",
    ascending=False
)

print(churn_plan)

#Análise geográfica
churn_region = (
    base
    .groupby("region")
    .agg(
        subscriptions=(
            "subscription_id",
            "count"
        ),

        cancellations=(
            "churn",
            "sum"
        )
    )
    .reset_index()
)

churn_region["churn_rate"] = (
    churn_region["cancellations"]
    /
    churn_region["subscriptions"]
)

churn_region = churn_region.sort_values(
    "churn_rate",
    ascending=False
)

print(churn_region)


#Análise de utilização
usage_analysis = (
    usage_metrics
    .groupby("customer_id")
    .agg(
        usage_records=(
            "usage_id",
            "count"
        ),

        total_logins=(
            "login_count",
            "sum"
        ),

        total_active_minutes=(
            "active_minutes",
            "sum"
        ),

        avg_logins=(
            "login_count",
            "mean"
        )
    )
    .reset_index()
)

#Depois, relacionaremos essas métricas à base de assinaturas
usage_analysis = usage_analysis.merge(
    base[
        [
            "customer_id",
            "subscription_id",
            "churn"
        ]
    ],
    on="customer_id",
    how="inner"
)

#Comparar
usage_by_churn = (
    usage_analysis
    .groupby("churn")
    .agg(
        customers=(
            "customer_id",
            "nunique"
        ),

        avg_usage_records=(
            "usage_records",
            "mean"
        ),

        avg_logins=(
            "total_logins",
            "mean"
        ),

        avg_active_minutes=(
            "total_active_minutes",
            "mean"
        )
    )
    .reset_index()
)

print(usage_by_churn)

#Análise de chamados
tickets_analysis = (
    support_tickets
    .groupby("customer_id")
    .agg(
        total_tickets=(
            "ticket_id",
            "count"
        ),

        avg_resolution_time=(
            "resolution_time",
            "mean"
        )
    )
    .reset_index()
)

#Relacionamento
tickets_analysis = tickets_analysis.merge(
    base[
        [
            "customer_id",
            "subscription_id",
            "churn"
        ]
    ],
    on="customer_id",
    how="inner"
)

#Comparação
ticket_comparison = (
    tickets_analysis
    .groupby("churn")
    .agg(
        avg_tickets=(
            "total_tickets",
            "mean"
        ),

        median_tickets=(
            "total_tickets",
            "median"
        ),

        avg_resolution=(
            "avg_resolution_time",
            "mean"
        )
    )
)

print(ticket_comparison)


#Análise de pagamentos
payment_analysis = (
    payments
    .groupby("status")
    .agg(
        transactions=(
            "payment_id",
            "count"
        ),

        total_amount=(
            "amount",
            "sum"
        )
    )
    .reset_index()
)

payment_analysis["percentage"] = (
    payment_analysis["transactions"]
    /
    payment_analysis["transactions"].sum()
)

print(payment_analysis)

#Agregar por Asssinatura
payment_customer = (
    payments
    .assign(
        failed=lambda x: (
            x["status"] == "Failed"
        ).astype(int)
    )
    .groupby("subscription_id")
    .agg(
        total_payments=(
            "payment_id",
            "count"
        ),

        failed_payments=(
            "failed",
            "sum"
        )
    )
    .reset_index()
)

payment_customer["failure_rate"] = (
    payment_customer["failed_payments"]


#Teste qui-quadrado: plano e churn
from scipy.stats import chi2_contingency

contingency = pd.crosstab(
    base["plan_name"],
    base["churn"]
)

chi2, p_value, dof, expected = (
    chi2_contingency(contingency)
)

print("Chi-square:", chi2)

print("P-value:", p_value)

print("Degrees of freedom:", dof)
  
#V de Cramér
import numpy as np

n = contingency.to_numpy().sum()

rows, cols = contingency.shape

cramers_v = np.sqrt(
    chi2 / (
        n * min(rows - 1, cols - 1)
    )
)

print("Cramer's V:", cramers_v)


#Teste Mann-Whitney: utilização e churn
from scipy.stats import mannwhitneyu

cancelled_usage = usage_analysis.loc[
    usage_analysis["churn"] == 1,
    "avg_logins"
]

active_usage = usage_analysis.loc[
    usage_analysis["churn"] == 0,
    "avg_logins"
]

statistic, p_value = mannwhitneyu(
    cancelled_usage,
    active_usage,
    alternative="two-sided"
)

print("U statistic:", statistic)

print("P-value:", p_value)


#Regressão logística
