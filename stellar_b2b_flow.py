from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset
import requests
import time

server = Server("https://horizon-testnet.stellar.org")

print("=== Creando participantes B2B ===")

# Crear cuentas
issuer = Keypair.random()
empresa_A = Keypair.random()
empresa_B = Keypair.random()

print("ISSUER:", issuer.public_key)
print("EMPRESA A:", empresa_A.public_key)
print("EMPRESA B:", empresa_B.public_key)

def fund(public_key):
    requests.get(f"https://friendbot.stellar.org?addr={public_key}")

# Financiar cuentas
fund(issuer.public_key)
fund(empresa_A.public_key)
fund(empresa_B.public_key)

time.sleep(3)

usdc = Asset("USDC", issuer.public_key)

# Función para imprimir balances
def print_balances(account_key, label):
    account = server.accounts().account_id(account_key).call()
    print(f"\nBalances de {label}:")
    for balance in account["balances"]:
        print(balance)

# Crear trustlines para A y B
for empresa in [empresa_A, empresa_B]:
    acc = server.load_account(empresa.public_key)
    tx = (
        TransactionBuilder(
            source_account=acc,
            network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
            base_fee=100
        )
        .append_change_trust_op(asset=usdc)
        .set_timeout(30)
        .build()
    )
    tx.sign(empresa)
    server.submit_transaction(tx)

time.sleep(2)

# Emitir 5000 USDC a Empresa A
issuer_account = server.load_account(issuer.public_key)

issue_tx = (
    TransactionBuilder(
        source_account=issuer_account,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100
    )
    .append_payment_op(
        destination=empresa_A.public_key,
        amount="5000",
        asset=usdc
    )
    .set_timeout(30)
    .build()
)

issue_tx.sign(issuer)
server.submit_transaction(issue_tx)

time.sleep(2)

print_balances(empresa_A.public_key, "EMPRESA A (ANTES TRANSFERENCIA)")
print_balances(empresa_B.public_key, "EMPRESA B (ANTES TRANSFERENCIA)")

# Transferencia B2B: A envía 1200 USDC a B
empresa_A_account = server.load_account(empresa_A.public_key)

transfer_tx = (
    TransactionBuilder(
        source_account=empresa_A_account,
        network_passphrase=Network.TESTNET_NETWORK_PASSPHRASE,
        base_fee=100
    )
    .append_payment_op(
        destination=empresa_B.public_key,
        amount="1200",
        asset=usdc
    )
    .set_timeout(30)
    .build()
)

transfer_tx.sign(empresa_A)

start = time.time()
response = server.submit_transaction(transfer_tx)
end = time.time()

print("\n=== Transferencia B2B ejecutada ===")
print("Hash:", response["hash"])
print("Fee (stroops):", response["fee_charged"])
print("Tiempo:", round(end - start, 3), "segundos")

time.sleep(2)

print_balances(empresa_A.public_key, "EMPRESA A (DESPUÉS)")
print_balances(empresa_B.public_key, "EMPRESA B (DESPUÉS)")