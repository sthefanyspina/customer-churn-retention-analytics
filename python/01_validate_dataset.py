import pandas as pd

customers = pd.read_csv(
    "../dataset/customers.csv",
    parse_dates=["registration_date"]
)

subscriptions = pd.read_csv(
    "../dataset/subscriptions.csv",
    parse_dates=["start_date", "end_date"]
)

plans = pd.read_csv(
    "../dataset/plans.csv"
)

payments = pd.read_csv(
    "../dataset/payments.csv",
    parse_dates=["payment_date"]
)

usage_metrics = pd.read_csv(
    "../dataset/usage_metrics.csv",
    parse_dates=["usage_date"]
)

support_tickets = pd.read_csv(
    "../dataset/support_tickets.csv",
    parse_dates=["created_at"]
)

cancellations = pd.read_csv(
    "../dataset/cancellations.csv",
    parse_dates=["cancellation_date"]
)

#Verificação de registros duplicados
tables = {
    "customers": customers,
    "subscriptions": subscriptions,
    "plans": plans,
    "payments": payments,
    "usage_metrics": usage_metrics,
    "support_tickets": support_tickets,
    "cancellations": cancellations
}

primary_keys = {
    "customers": "customer_id",
    "subscriptions": "subscription_id",
    "plans": "plan_id",
    "payments": "payment_id",
    "usage_metrics": "usage_id",
    "support_tickets": "ticket_id",
    "cancellations": "cancellation_id"
}

for name, df in tables.items():

    column = primary_keys[name]

    duplicates = df[column].duplicated().sum()

    print(
        f"{name}: {duplicates} duplicados"
    )


#Verificação de valores ausentes
for name, df in tables.items():

    print(f"\nTabela: {name}")

    missing = df.isnull().sum()

    missing_percentage = (
        missing / len(df) * 100
    )

    result = pd.DataFrame({
        "missing": missing,
        "percentage": missing_percentage
    })

    print(
        result[result["missing"] > 0]
    )

#Validação dos relacionamentos
invalid_customers = subscriptions[
    ~subscriptions["customer_id"].isin(
        customers["customer_id"]
    )
]

print(
    "Assinaturas com clientes inexistentes:",
    len(invalid_customers)
)

Repita a lógica para:
- subscriptions.plan_id → plans.plan_id
- payments.subscription_id → subscriptions.subscription_id
- usage_metrics.customer_id → customers.customer_id
- support_tickets.customer_id → customers.customer_id
- cancellations.subscription_id → subscriptions.subscription_id


#Verificação de consistência temporal
invalid_dates = subscriptions[
    subscriptions["end_date"].notna()
    &
    (
        subscriptions["end_date"]
        < subscriptions["start_date"]
    )
]

print(
    "Assinaturas com datas inválidas:",
    len(invalid_dates)
)

print(
    "Canceladas sem data de encerramento:",
    len(
        subscriptions[
            (subscriptions["status"] == "Cancelled")
            &
            (subscriptions["end_date"].isna())
        ]
    )
)

print(
    "Ativas com data de encerramento:",
    len(
        subscriptions[
            (subscriptions["status"] == "Active")
            &
            (subscriptions["end_date"].notna())
        ]
    )
)
