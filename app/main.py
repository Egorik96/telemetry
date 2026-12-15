import argparse
import csv
import os
import time
from integration.settings import Settings
from integration.repository import MssqlRepository
from integration.simulator import simulate
from integration.service import process_telemetry


def connect_mssql(settings: Settings, db_name="master"):
    import pymssql
    return pymssql.connect(
        server=settings.db_host, port=settings.db_port,
        user=settings.db_user, password=settings.db_password,
        database=db_name, autocommit=True
    )


def wait_for_db(settings, db_name="master"):
    print(f"Подключение к базе данных ({db_name})...")
    for i in range(40):
        try:
            conn = connect_mssql(settings, db_name)
            print("Успешно подключено!")
            return conn
        except Exception as e:
            print(f"Ожидание базы ({i+1}/40)... Ошибка: {e}")
            time.sleep(2)
    raise Exception("Не удалось подключиться к базе данных.")


def cmd_init(conn):
    print("Применение схемы БД...")
    with open("db/init.sql", "r", encoding="utf-8") as f:
        sql = f.read()

    queries = sql.split("GO")
    cur = conn.cursor()
    for q in queries:
        if q.strip():
            cur.execute(q)
    print("Схема применена.")


def cmd_ingest(conn, count, seed):

    cmd_import1c(conn)

    print(f"Генерация {count} замеров...")
    cur = conn.cursor()
    cur.execute("SELECT code FROM dbo.machine WHERE is_active = 1")
    machines = [row[0] for row in cur.fetchall()]

    if not machines:
        print("В базе нет станков! Сначала запустите init.")
        return

    batch = simulate(machines, count, seed)
    repo = MssqlRepository(conn)

    accepted, rejected, anomalies = process_telemetry(batch, repo)
    print(f"Обработано: принято {accepted}, отклонено {rejected}, "
          f"найдено аномалий {anomalies}")


def cmd_report(conn):
    print("Формирование отчета по аномалиям...")
    cur = conn.cursor()
    cur.execute(
        "SELECT m.code, COUNT(a.id) AS anomaly_count "
        "FROM dbo.machine m "
        "LEFT JOIN dbo.anomaly a ON m.id = a.machine_id "
        "WHERE m.is_active = 1 "
        "GROUP BY m.code "
        "ORDER BY anomaly_count DESC"
    )
    rows = cur.fetchall()
    print(f"{'Код станка':<15} | {'Кол-во аномалий':<15}")
    print("-" * 35)
    for row in rows:
        print(f"{row[0]:<15} | {row[1]:<15}")

    import sys
    if sys.stdin.isatty():
        input("\nНажмите Enter, чтобы закрыть окно...")


def cmd_export_anomalies(conn):
    print("Выгрузка аномалий в CSV для 1С...")
    repo = MssqlRepository(conn)
    anomalies = repo.get_anomalies()

    if not anomalies:
        print("Аномалий нет.")
        return

    os.makedirs("exchange", exist_ok=True)
    filename = "exchange/anomalies_export.csv"

    with open(filename, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow([
            "anomaly_id", "machine_id", "timestamp",
            "anomaly_type", "value", "threshold", "severity", "rule"
        ])
        for a in anomalies:
            writer.writerow([
                a.anomaly_id, a.machine_code, a.ts.isoformat(),
                a.type, a.value, a.threshold, a.severity, a.rule
            ])

    print(f"Успешно выгружено {len(anomalies)} аномалий в {filename}")
    repo.mark_as_exported()


def cmd_import1c(conn):
    print("Загрузка справочника станков из 1С...")
    filename = "exchange/spravochnik_stankov.csv"
    if not os.path.exists(filename):
        print(f"Файл {filename} не найден. Сначала выгрузите его из 1С.")
        return

    cur = conn.cursor()
    new_machines = []

    with open(filename, "r", encoding="utf-8-sig") as f:
        reader = csv.reader(f, delimiter=";")
        next(reader)

        for row in reader:
            if len(row) >= 2:
                code = row[0].strip()
                name = row[1].strip()
                new_machines.append(code)

                cur.execute(
                    "SELECT id FROM dbo.machine WHERE code = %s", (code,))
                res = cur.fetchone()

                if res:
                    cur.execute(
                        "UPDATE dbo.machine SET name = %s, is_active = 1 WHERE code = %s",
                        (name, code)
                    )
                else:

                    cur.execute(
                        "INSERT INTO dbo.machine (code, name, is_active) VALUES (%s, %s, 1)",
                        (code, name)
                    )

    cur.execute("SELECT id, code FROM dbo.machine")
    db_machines = cur.fetchall()

    for db_id, db_code in db_machines:
        if db_code not in new_machines:
            cur.execute(
                "UPDATE dbo.machine SET is_active = 0 WHERE id = %s", (db_id,))
            print(f"Станок {db_code} помечен как неактивный.")

    print(
        f"Справочник синхронизирован. Активных станков: {len(new_machines)}.")


def main():
    parser = argparse.ArgumentParser(description="Конвейер телеметрии")
    parser.add_argument(
        "command",
        choices=["init", "ingest", "report", "export_anomalies", "import1c"],
        help="Команда"
    )
    parser.add_argument(
        "--count", type=int, default=50,
        help="Кол-во замеров для ingest"
    )
    parser.add_argument(
        "--seed", type=int, default=42,
        help="Сид для генератора"
    )
    args = parser.parse_args()

    settings = Settings.from_env()

    if args.command == "init":
        conn = wait_for_db(settings, db_name="master")
        cmd_init(conn)
    elif args.command == "ingest":
        conn = wait_for_db(settings, db_name="telemetry")
        cmd_ingest(conn, args.count, args.seed)
    elif args.command == "report":
        conn = wait_for_db(settings, db_name="telemetry")
        cmd_report(conn)
    elif args.command == "export_anomalies":
        conn = wait_for_db(settings, db_name="telemetry")
        cmd_export_anomalies(conn)
    elif args.command == "import1c":
        conn = wait_for_db(settings, db_name="telemetry")
        cmd_import1c(conn)


if __name__ == "__main__":
    main()
