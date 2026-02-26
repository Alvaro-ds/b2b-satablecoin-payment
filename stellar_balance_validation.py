from stellar_sdk import Keypair, Server, TransactionBuilder, Network, Asset
import requests
import time

server = Server("https://horizon-testnet.stellar.org")

print("=== Generando cuentas ===")

issuer = Keypair.random()
distributor = Keypair.random()

print("ISSUER:", issuer.public_key)
print("DISTRIBUTOR:", distributor.public_key)

def fund_account(public_key):
    requests.get(f"https://friendbot.stellar.org?addr={public_key}")

fund_account(issuer.public_key)
fund_account(distributor.public_key)

time.sleep(3)

usdc = Asset("USDC", issuer.public_key)

# Mostrar balances iniciales
def print_balances(public_key, label):
    account = server.accounts().account_id(public_key).call()
    print(f"\nBalances de {label}:")
    for balance in account["balances"]:
        print(balance)

print_balances(distributor.public_key, "DISTRIBUTOR (ANTES)")

# Crear trustline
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

time.sleep(2)

# Emitir USDC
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
server.submit_transaction(issue_tx)

time.sleep(2)

print_balances(distributor.public_key, "DISTRIBUTOR (DESPUÉS)")