from pyrogram import Client

api_id = 36002060
api_hash = "3a2fb64dbb9153b1617b6a468666ca66"
session = "BQIlWQwAs0DkTYijgLz_D3ip8g8_GXhf0SehrFU3iX5NxPjq5yiMIRLGtwONA4p8DnVTpYmXitEnwBHJbvimF4766CvGnXN596aL78NjP0VMtx1qVI98pSAOm-518qOu5rYy-2MDFNO6GubvctSgGjev0xoRp80wnTQmfbUqC-cbcaJreKmYFHQsdR1YAJkFfhaoz7gQPFeURp2TI5-YNe8IFTj5k2oSUWnJnrqwBV4VvLyZ7HpWp9aCBAM7bpKn1F-z8dJRzPuQJ0_8knzf86nwbOK2lxoanvjCqzVKpY5gwb1Xuc0VQx2VMHTZAy_4MXFN8pOfqCWqF2KJleZOl73aV8IpuAAAAAE22YfIAA"

with Client(
    name="test_session",
    session_string=session,
    api_id=api_id,
    api_hash=api_hash
) as app:
    me = app.get_me()
    print("Logged in as:", me.first_name)
