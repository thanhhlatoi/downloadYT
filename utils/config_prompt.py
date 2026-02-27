# Thêm phần POT Provider
import config


print("\nPOT Provider (để bypass 'Sign in to confirm you're not a bot'):")
pot_enabled = input("Sử dụng POT Provider? (y/n): ").lower() == 'y'

pot_type = "plugin"
if pot_enabled:
    pot_type = input("Loại POT Provider (plugin/server): ").lower() or "plugin"
    if pot_type == "server":
        pot_url = input("URL server POT (mặc định http://127.0.0.1:4416): ") or "http://127.0.0.1:4416"
        config["pot_server_url"] = pot_url

config["pot_provider_enabled"] = pot_enabled
config["pot_provider_type"] = pot_type