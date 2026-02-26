from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset
import requests
import time

server = Server("https://horizon-testnet.stellar.org")

print("=== Generando cuentas ===")

# Crear cuentas
issuer = Keypair.random()
distributor = Keypair.random()

print("Cuenta ISSUER:", issuer.public_key)
print("Cuenta DISTRIBUTOR:", distributor.public_key)

# Financiar cuentas
def fund_account(public_key):
    response = requests.get(f"https://friendbot.stellar.org?addr={public_key}")
    if response.status_code == 200:
        print(f"Cuenta {public_key} financiada.")
    else:
        print("Error financiando cuenta.")

fund_account(issuer.public_key)
fund_account(distributor.public_key)

time.sleep(3)

print("\n=== Creando activo USDC simulado ===")

usdc = Asset("USDC", issuer.public_key)

# Crear trustline en distributor
distributor_account = server.load_account(distributor.public_key)

trust_tx = (
    TransactionBuilder(
        source_account=distributor_account,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100
    )
    .append_change_trust_op(asset=usdc)
    .set_timeout(30)
    .build()
)

trust_tx.sign(distributor)
server.submit_transaction(trust_tx)

print("Trustline creada.")

time.sleep(2)

print("\n=== Emisión de USDC ===")

issuer_account = server.load_account(issuer.public_key)

issue_tx = (
    TransactionBuilder(
        source_account=issuer_account,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100
    )
    .append_payment_op(
        destination=distributor.public_key,
        amount="1000",
        asset=usdc
    )
    .set_timeout(30)
    .build()
)

issue_tx.sign(issuer)

start_time = time.time()
response = server.submit_transaction(issue_tx)
end_time = time.time()

print("\n=== Resultado ===")
print("Hash:", response["hash"])
print("Fee (stroops):", response["fee_charged"])
print("Tiempo:", round(end_time - start_time, 3), "segundos")