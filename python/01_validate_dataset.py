
"""
CLOUDFLOW - CUSTOMER CHURN & RETENTION ANALYTICS

PARTE 1: VALIDACAO E PREPARACAO DOS DADOS

Estrutura esperada:

CloudFlow/
    dataset/
        customers.csv
        subscriptions.csv
        plans.csv
        payments.csv
        usage_metrics.csv
        support_tickets.csv
        cancellations.csv
        subscription_metrics.csv
        customer_metrics.csv

    python/
        01_validate_dataset.py

    outputs/
        validation/
"""

# ============================================================
# 1. IMPORTACAO DAS BIBLIOTECAS
# ============================================================

from pathlib import Path
import sys
import pandas as pd


# ============================================================
# 2. CONFIGURACAO DOS CAMINHOS
# ============================================================

PROJECT_DIR = Path(__file__).resolve().parent.parent

DATASET_DIR = PROJECT_DIR / "dataset"

OUTPUT_DIR = PROJECT_DIR / "outputs" / "validation"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ============================================================
# 3. CONFIGURACAO DAS TABELAS
# ============================================================

REQUIRED_COLUMNS = {

    "customers": [
        "customer_id",
        "region",
        "industry",
        "registration_date"
    ],

    "subscriptions": [
        "subscription_id",
        "customer_id",
        "plan_id",
        "start_date",
        "end_date",
        "status"
    ],

    "plans": [
        "plan_id",
        "plan_name",
        "monthly_price"
    ],

    "payments": [
        "payment_id",
        "subscription_id",
        "amount",
        "payment_date",
        "status"
    ],

    "usage_metrics": [
        "customer_id",
        "usage_date",
        "login_count",
        "active_minutes",
        "features_used"
    ],

    "support_tickets": [
        "ticket_id",
        "customer_id",
        "category",
        "created_at",
        "resolution_time"
    ],

    "cancellations": [
        "cancellation_id",
        "customer_id",
        "cancellation_date",
        "reason"
    ]

}


# Arquivos complementares

OPTIONAL_FILES = [

    "subscription_metrics.csv",

    "customer_metrics.csv"

]


# Colunas que devem ser convertidas para data

DATE_COLUMNS = {

    "customers": [
        "registration_date"
    ],

    "subscriptions": [
        "start_date",
        "end_date"
    ],

    "payments": [
        "payment_date"
    ],

    "usage_metrics": [
        "usage_date"
    ],

    "support_tickets": [
        "created_at"
    ],

    "cancellations": [
        "cancellation_date"
    ]

}


# Chaves primarias

PRIMARY_KEYS = {

    "customers": "customer_id",

    "subscriptions": "subscription_id",

    "plans": "plan_id",

    "payments": "payment_id",

    "usage_metrics": "usage_id",

    "support_tickets": "ticket_id",

    "cancellations": "cancellation_id"

}


# Quantidades esperadas

EXPECTED_ROW_COUNTS = {

    "customers": 50000,

    "subscriptions": 65000,

    "plans": 4,

    "payments": 600000,

    "usage_metrics": 1000000,

    "support_tickets": 150000,

    "cancellations": 15000

}


# Relacionamentos entre tabelas

FOREIGN_KEYS = [

    (
        "subscriptions",
        "customer_id",
        "customers",
        "customer_id"
    ),

    (
        "subscriptions",
        "plan_id",
        "plans",
        "plan_id"
    ),

    (
        "payments",
        "subscription_id",
        "subscriptions",
        "subscription_id"
    ),

    (
        "usage_metrics",
        "customer_id",
        "customers",
        "customer_id"
    ),

    (
        "support_tickets",
        "customer_id",
        "customers",
        "customer_id"
    ),

    (
        "cancellations",
        "customer_id",
        "customers",
        "customer_id"
    )

]


# ============================================================
# 4. ESTRUTURAS PARA ARMAZENAR RESULTADOS
# ============================================================

issues = []

null_records = []

table_data = {}


def add_issue(severity, table, check, details):

    issues.append({

        "severity": severity,

        "table": table,

        "check": check,

        "details": str(details)

    })


def print_section(title):

    print("\n" + "=" * 85)

    print(title)

    print("=" * 85)


# ============================================================
# 5. CARREGAMENTO DOS ARQUIVOS
# ============================================================

def load_table(table_name):

    file_path = DATASET_DIR / f"{table_name}.csv"

    if not file_path.exists():

        add_issue(
            "ERRO",
            table_name,
            "arquivo_ausente",
            f"Arquivo nao encontrado: {file_path}"
        )

        print(f"[ERRO] Arquivo nao encontrado: {file_path}")

        return None


    try:

        df = pd.read_csv(
            file_path,
            low_memory=False
        )

    except Exception as error:

        add_issue(
            "ERRO",
            table_name,
            "leitura_csv",
            error
        )

        print(f"[ERRO] Erro na leitura: {error}")

        return None


    # Verificar colunas obrigatorias

    missing_columns = sorted(

        set(REQUIRED_COLUMNS[table_name])
        -
        set(df.columns)

    )

    if missing_columns:

        add_issue(
            "ERRO",
            table_name,
            "colunas_ausentes",
            missing_columns
        )

        print(
            f"[ERRO] {table_name}: "
            f"colunas ausentes: {missing_columns}"
        )

        return None


    # Converter datas

    for column in DATE_COLUMNS.get(table_name, []):

        original_non_null = df[column].notna()

        converted = pd.to_datetime(
            df[column],
            errors="coerce"
        )

        invalid_count = int(
            (
                original_non_null
                &
                converted.isna()
            ).sum()
        )

        df[column] = converted

        if invalid_count > 0:

            add_issue(
                "ERRO",
                table_name,
                f"datas_invalidas_{column}",
                f"{invalid_count} datas invalidas"
            )


    print(
        f"[OK] {table_name:<20} "
        f"{len(df):>10,} registros"
    )

    return df


def load_optional_file(filename):

    file_path = DATASET_DIR / filename

    if not file_path.exists():

        print(
            f"[INFO] Arquivo complementar nao encontrado: "
            f"{filename}"
        )

        return


    try:

        df = pd.read_csv(
            file_path,
            low_memory=False
        )

        table_name = filename.replace(".csv", "")

        table_data[table_name] = df

        print(
            f"[OK] {table_name:<20} "
            f"{len(df):>10,} registros "
            "(complementar)"
        )

    except Exception as error:

        add_issue(
            "ERRO",
            filename,
            "leitura_csv_complementar",
            error
        )


# ============================================================
# 6. VALIDACAO DA QUANTIDADE DE REGISTROS
# ============================================================

def validate_row_counts():

    print_section("VOLUME DE REGISTROS")

    for table_name, expected in EXPECTED_ROW_COUNTS.items():

        if table_name not in table_data:

            continue

        actual = len(table_data[table_name])

        difference = actual - expected

        status = (
            "OK"
            if difference == 0
            else "ATENCAO"
        )

        print(

            f"{table_name:<20} "

            f"Esperado: {expected:>10,} | "

            f"Encontrado: {actual:>10,} | "

            f"Diferenca: {difference:>8,} "

            f"[{status}]"

        )

        if difference != 0:

            add_issue(
                "AVISO",
                table_name,
                "volume_diferente",
                f"Esperado: {expected}; encontrado: {actual}"
            )


# ============================================================
# 7. VALIDACAO DAS CHAVES PRIMARIAS
# ============================================================

def validate_primary_keys():

    print_section("CHAVES PRIMARIAS")

    for table_name, column in PRIMARY_KEYS.items():

        if table_name not in table_data:

            continue

        df = table_data[table_name]

        if column not in df.columns:

            if table_name == "usage_metrics":

                print(
                    "[INFO] usage_id nao existe. "
                    "Validacao ignorada."
                )

                continue

            add_issue(
                "ERRO",
                table_name,
                "chave_primaria_ausente",
                column
            )

            continue


        null_keys = int(
            df[column].isna().sum()
        )

        duplicated_keys = int(
            df[column].duplicated().sum()
        )


        print(

            f"{table_name}.{column} | "

            f"Nulos: {null_keys:,} | "

            f"Duplicados: {duplicated_keys:,}"

        )


        if null_keys > 0:

            add_issue(
                "ERRO",
                table_name,
                "chave_primaria_nula",
                f"{null_keys} registros"
            )


        if duplicated_keys > 0:

            add_issue(
                "ERRO",
                table_name,
                "chave_primaria_duplicada",
                f"{duplicated_keys} registros"
            )


# ============================================================
# 8. VALIDACAO DE VALORES NULOS
# ============================================================

def validate_nulls():

    print_section("VALORES AUSENTES")

    for table_name, df in table_data.items():

        null_counts = df.isna().sum()

        null_counts = null_counts[
            null_counts > 0
        ]


        if null_counts.empty:

            print(
                f"{table_name}: nenhum valor nulo."
            )

            continue


        print(f"\nTabela: {table_name}")


        for column, count in null_counts.items():

            percentage = (
                count / len(df) * 100
                if len(df)
                else 0
            )

            print(

                f"{column:<25} "

                f"{count:>10,} "

                f"({percentage:.2f}%)"

            )


            null_records.append({

                "table": table_name,

                "column": column,

                "null_count": int(count),

                "null_percentage": round(
                    percentage,
                    4
                )

            })


# ============================================================
# 9. VALIDACAO DE INTEGRIDADE REFERENCIAL
# ============================================================

def validate_foreign_keys():

    print_section("INTEGRIDADE REFERENCIAL")


    for (
        child_table,
        fk_column,
        parent_table,
        pk_column
    ) in FOREIGN_KEYS:


        if (
            child_table not in table_data
            or parent_table not in table_data
        ):

            continue


        child_df = table_data[child_table]

        parent_df = table_data[parent_table]


        if (
            fk_column not in child_df.columns
            or pk_column not in parent_df.columns
        ):

            print(
                f"[INFO] Relacionamento ignorado: "
                f"{child_table}.{fk_column}"
            )

            continue


        valid_parent_keys = set(
            parent_df[pk_column].dropna().unique()
        )


        non_null_fk = child_df[fk_column].dropna()


        invalid_count = int(

            (
                ~non_null_fk.isin(valid_parent_keys)
            ).sum()

        )


        null_count = int(
            child_df[fk_column].isna().sum()
        )


        print(

            f"{child_table}.{fk_column} -> "

            f"{parent_table}.{pk_column} | "

            f"Invalidas: {invalid_count:,} | "

            f"Nulos: {null_count:,}"

        )


        if invalid_count > 0:

            add_issue(
                "ERRO",
                child_table,
                f"fk_invalida_{fk_column}",
                f"{invalid_count} referencias inexistentes"
            )


    # Verificacao adicional:
    # payments.customer_id, quando existir.

    if (
        "payments" in table_data
        and "customer_id" in table_data["payments"].columns
    ):

        payments = table_data["payments"]

        customers = table_data["customers"]

        valid_customers = set(
            customers["customer_id"].dropna().unique()
        )

        invalid = int(

            (
                ~payments["customer_id"]
                .dropna()
                .isin(valid_customers)
            ).sum()

        )

        print(
            "payments.customer_id -> customers.customer_id | "
            f"Invalidas: {invalid:,}"
        )

        if invalid:

            add_issue(
                "ERRO",
                "payments",
                "fk_invalida_customer_id",
                f"{invalid} referencias inexistentes"
            )


    # Verificacao adicional:
    # cancellations.subscription_id, quando existir.

    if (
        "cancellations" in table_data
        and "subscription_id" in table_data["cancellations"].columns
    ):

        cancellations = table_data["cancellations"]

        subscriptions = table_data["subscriptions"]

        valid_subscriptions = set(
            subscriptions["subscription_id"].dropna().unique()
        )

        invalid = int(

            (
                ~cancellations["subscription_id"]
                .dropna()
                .isin(valid_subscriptions)
            ).sum()

        )

        print(
            "cancellations.subscription_id -> "
            f"subscriptions.subscription_id | "
            f"Invalidas: {invalid:,}"
        )

        if invalid:

            add_issue(
                "ERRO",
                "cancellations",
                "fk_invalida_subscription_id",
                f"{invalid} referencias inexistentes"
            )


# ============================================================
# 10. VALIDACAO DAS ASSINATURAS
# ============================================================

def validate_subscription_rules():

    print_section("REGRAS DE NEGOCIO - ASSINATURAS")

    if "subscriptions" not in table_data:

        return


    subs = table_data["subscriptions"].copy()


    status = (
        subs["status"]
        .astype("string")
        .str.strip()
        .str.lower()
    )


    print("\nDistribuicao de status:")

    print(
        status.value_counts(
            dropna=False
        )
    )


    allowed_status = {

        "active",
        "cancelled",
        "canceled",
        "suspended",
        "paused",
        "expired"

    }


    unexpected = sorted(

        set(status.dropna().unique())
        -
        allowed_status

    )


    if unexpected:

        add_issue(
            "AVISO",
            "subscriptions",
            "status_nao_reconhecido",
            unexpected
        )


    cancelled_mask = status.isin({
        "cancelled",
        "canceled"
    })

    active_mask = status.eq("active")


    cancelled_without_end = int(

        (
            cancelled_mask
            &
            subs["end_date"].isna()
        ).sum()

    )


    active_with_end = int(

        (
            active_mask
            &
            subs["end_date"].notna()
        ).sum()

    )


    end_before_start = int(

        (

            subs["end_date"].notna()

            &

            subs["start_date"].notna()

            &

            (
                subs["end_date"]
                <
                subs["start_date"]
            )

        ).sum()

    )


    print(
        "\nCanceladas sem end_date:",
        cancelled_without_end
    )

    print(
        "Ativas com end_date:",
        active_with_end
    )

    print(
        "end_date anterior a start_date:",
        end_before_start
    )


    if cancelled_without_end:

        add_issue(
            "AVISO",
            "subscriptions",
            "cancelada_sem_end_date",
            cancelled_without_end
        )


    if active_with_end:

        add_issue(
            "AVISO",
            "subscriptions",
            "ativa_com_end_date",
            active_with_end
        )


    if end_before_start:

        add_issue(
            "ERRO",
            "subscriptions",
            "data_final_anterior_data_inicial",
            end_before_start
        )


    # Validar ciclo de cobranca, quando existir.

    if "billing_cycle" in subs.columns:

        cycles = (
            subs["billing_cycle"]
            .astype("string")
            .str.strip()
            .str.lower()
        )

        print("\nDistribuicao de billing_cycle:")

        print(
            cycles.value_counts(dropna=False)
        )

        unexpected_cycles = sorted(

            set(cycles.dropna().unique())
            -
            {
                "monthly",
                "annual",
                "yearly"
            }

        )

        if unexpected_cycles:

            add_issue(
                "AVISO",
                "subscriptions",
                "billing_cycle_nao_reconhecido",
                unexpected_cycles
            )

    else:

        add_issue(
            "AVISO",
            "subscriptions",
            "billing_cycle_ausente",
            "Nao sera possivel separar cobrancas mensais e anuais."
        )


# ============================================================
# 11. VALIDACAO DOS CAMPOS NUMERICOS
# ============================================================

def validate_numeric_rules():

    print_section("VALIDACAO DOS CAMPOS NUMERICOS")


    numeric_rules = {

        "plans": [
            "monthly_price",
            "annual_price"
        ],

        "payments": [
            "amount"
        ],

        "usage_metrics": [
            "login_count",
            "active_minutes",
            "features_used"
        ],

        "support_tickets": [
            "resolution_time"
        ]

    }


    for table_name, columns in numeric_rules.items():

        if table_name not in table_data:

            continue


        df = table_data[table_name]


        for column in columns:

            if column not in df.columns:

                continue


            converted = pd.to_numeric(
                df[column],
                errors="coerce"
            )


            invalid_conversion = int(

                (
                    df[column].notna()
                    &
                    converted.isna()
                ).sum()

            )


            negative_count = int(
                (converted.dropna() < 0).sum()
            )


            print(

                f"{table_name}.{column} | "

                f"Nao numericos: {invalid_conversion:,} | "

                f"Negativos: {negative_count:,}"

            )


            if invalid_conversion:

                add_issue(
                    "ERRO",
                    table_name,
                    f"valor_nao_numerico_{column}",
                    invalid_conversion
                )


            if negative_count:

                add_issue(
                    "AVISO",
                    table_name,
                    f"valor_negativo_{column}",
                    negative_count
                )


# ============================================================
# 12. CONSISTENCIA DOS CANCELAMENTOS
# ============================================================

def validate_cancellation_consistency():

    print_section("CONSISTENCIA DOS CANCELAMENTOS")


    if (
        "cancellations" not in table_data
        or "subscriptions" not in table_data
    ):

        return


    cancellations = table_data["cancellations"]

    subscriptions = table_data["subscriptions"]


    print(
        "Registros em cancellations:",
        len(cancellations)
    )


    status = (
        subscriptions["status"]
        .astype("string")
        .str.strip()
        .str.lower()
    )


    cancelled_count = int(

        status.isin({
            "cancelled",
            "canceled"
        }).sum()

    )


    print(
        "Assinaturas com status cancelado:",
        cancelled_count
    )


    if len(cancellations) != cancelled_count:

        add_issue(
            "AVISO",
            "cancellations",
            "divergencia_tabela_cancelamentos",
            (
                "Quantidade de registros em cancellations "
                "diferente da quantidade de assinaturas canceladas."
            )
        )


    if "subscription_id" in cancellations.columns:

        duplicate_subscriptions = int(

            cancellations["subscription_id"]
            .dropna()
            .duplicated()
            .sum()

        )


        print(
            "Subscription IDs duplicados em cancellations:",
            duplicate_subscriptions
        )


        if duplicate_subscriptions:

            add_issue(
                "AVISO",
                "cancellations",
                "cancelamentos_duplicados",
                duplicate_subscriptions
            )


        ids_cancel_table = set(

            cancellations["subscription_id"]
            .dropna()
            .unique()

        )


        ids_cancel_subs = set(

            subscriptions.loc[
                status.isin({"cancelled", "canceled"}),
                "subscription_id"
            ].dropna().unique()

        )


        only_in_cancellations = len(
            ids_cancel_table - ids_cancel_subs
        )

        only_in_subscriptions = len(
            ids_cancel_subs - ids_cancel_table
        )


        print(
            "IDs sem status cancelado na tabela subscriptions:",
            only_in_cancellations
        )

        print(
            "IDs cancelados sem registro em cancellations:",
            only_in_subscriptions
        )


        if only_in_cancellations or only_in_subscriptions:

            add_issue(
                "AVISO",
                "cancellations",
                "ids_cancelamento_divergentes",
                (
                    f"Somente cancellations: {only_in_cancellations}; "
                    f"somente subscriptions: {only_in_subscriptions}"
                )
            )


# ============================================================
# 13. EXPORTACAO DOS RELATORIOS
# ============================================================

def export_reports():

    issues_df = pd.DataFrame(

        issues,

        columns=[
            "severity",
            "table",
            "check",
            "details"
        ]

    )


    nulls_df = pd.DataFrame(

        null_records,

        columns=[
            "table",
            "column",
            "null_count",
            "null_percentage"
        ]

    )


    # Relatorio de problemas

    issues_df.to_csv(

        OUTPUT_DIR / "validation_issues.csv",

        index=False,

        encoding="utf-8-sig"

    )


    # Relatorio de valores nulos

    nulls_df.to_csv(

        OUTPUT_DIR / "null_report.csv",

        index=False,

        encoding="utf-8-sig"

    )


    # Resumo das tabelas

    summary_rows = []


    for table_name, df in table_data.items():

        summary_rows.append({

            "table": table_name,

            "rows": len(df),

            "columns": len(df.columns),

            "memory_mb_approx": round(

                df.memory_usage(deep=True).sum()
                /
                (1024 ** 2),

                2

            )

        })


    summary_df = pd.DataFrame(summary_rows)


    summary_df.to_csv(

        OUTPUT_DIR / "validation_summary.csv",

        index=False,

        encoding="utf-8-sig"

    )


    print_section("RELATORIOS GERADOS")


    print(
        "Problemas:",
        OUTPUT_DIR / "validation_issues.csv"
    )

    print(
        "Valores nulos:",
        OUTPUT_DIR / "null_report.csv"
    )

    print(
        "Resumo:",
        OUTPUT_DIR / "validation_summary.csv"
    )


# ============================================================
# 14. RESUMO FINAL
# ============================================================

def print_final_summary():

    print_section("RESUMO FINAL DA AUDITORIA")


    if not issues:

        print(
            "Nenhum problema ou aviso identificado."
        )

        return


    issues_df = pd.DataFrame(issues)


    print(
        issues_df["severity"].value_counts()
    )


    errors = int(

        (
            issues_df["severity"] == "ERRO"
        ).sum()

    )


    warnings = int(

        (
            issues_df["severity"] == "AVISO"
        ).sum()

    )


    print("\nTotal de erros:", errors)

    print("Total de avisos:", warnings)

    print(
        "\nConsulte validation_issues.csv "
        "para verificar os detalhes."
    )


# ============================================================
# 15. EXECUCAO PRINCIPAL
# ============================================================

def main():

    print("\nCLOUDFLOW - VALIDACAO DO DATASET")

    print("Pasta do projeto:", PROJECT_DIR)

    print("Pasta dos dados:", DATASET_DIR)


    if not DATASET_DIR.exists():

        print(
            "\n[ERRO] Pasta dataset nao encontrada."
        )

        sys.exit(1)


    # Carregar tabelas principais

    print_section("CARREGAMENTO DOS ARQUIVOS")


    for table_name in REQUIRED_COLUMNS:

        df = load_table(table_name)

        if df is not None:

            table_data[table_name] = df


    # Carregar arquivos complementares

    print_section("ARQUIVOS COMPLEMENTARES")


    for filename in OPTIONAL_FILES:

        load_optional_file(filename)


    # Executar validacoes

    validate_row_counts()

    validate_primary_keys()

    validate_nulls()

    validate_foreign_keys()

    validate_subscription_rules()

    validate_numeric_rules()

    validate_cancellation_consistency()


    # Exportar resultados

    export_reports()


    # Apresentar resumo

    print_final_summary()


    # Encerrar com codigo de erro se houver erros estruturais.

    error_count = sum(

        1

        for item in issues

        if item["severity"] == "ERRO"

    )


    if error_count > 0:

        sys.exit(2)


# ============================================================
# 16. INICIALIZACAO
# ============================================================

if __name__ == "__main__":

    main()
