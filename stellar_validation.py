from stellar_sdk import Keypair, Server, TransactionBuilder, Network
from stellar_sdk import Asset
from stellar_sdk.exceptions import NotFoundError
import requests
import time

# Conectar a testnet
server = Server("https://horizon-testnet.stellar.org")

print("=== Generando cuentas ===")

# Crear cuentas
source_keypair = Keypair.random()
destination_keypair = Keypair.random()

print("Cuenta ORIGEN:", source_keypair.public_key)
print("Cuenta DESTINO:", destination_keypair.public_key)

# Financiar cuentas usando Friendbot
def fund_account(public_key):
    response = requests.get(f"https://friendbot.stellar.org?addr={public_key}")
    if response.status_code == 200:
        print(f"Cuenta {public_key} financiada correctamente.")
    else:
        print("Error financiando cuenta.")

fund_account(source_keypair.public_key)
fund_account(destination_keypair.public_key)

time.sleep(3)

print("\n=== Enviando transacción ===")

# Cargar cuenta origen desde la red
source_account = server.load_account(source_keypair.public_key)

# Construir transacción
transaction = (
    TransactionBuilder(
        source_account=source_account,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100
    )
    .append_payment_op(
        destination=destination_keypair.public_key,
        amount="10",
        asset=Asset.native()
    )
    .set_timeout(30)
    .build()
)

# Firmar transacción
transaction.sign(source_keypair)

# Medir tiempo de envío
start_time = time.time()
response = server.submit_transaction(transaction)
end_time = time.time()

print("\n=== Resultado ===")
print("Hash de transacción:", response["hash"])
print("Fee cobrada (stroops):", response["fee_charged"])
print("Tiempo de ejecución:", round(end_time - start_time, 3), "segundos")
