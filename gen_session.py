from pyrogram import Client

api_id = 36002060          # example: 12345678
api_hash = "3a2fb64dbb9153b1617b6a468666ca66"    # example: "abcd1234efgh5678"

with Client(
    name="temp_session",
    api_id=api_id,
    api_hash=api_hash
) as app:
    print("\n==============================")
    print("YOUR SESSION STRING:")
    print("==============================\n")
    print(app.export_session_string())
