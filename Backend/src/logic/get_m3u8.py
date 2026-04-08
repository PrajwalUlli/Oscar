import base64
import hashlib
import json
import re
from urllib.parse import urlparse

import requests
from cryptography.hazmat.backends import default_backend
from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes


def decrypt_stream(
    embed_link: str, session: requests.Session = None
) -> tuple[str, list[str], str, Exception | None]:
    if session is None:
        session = requests.Session()
    if any(
        domain in embed_link
        for domain in [
            "vidsrc.xyz",
            "vidsrc.me",
            "vidsrc.to",
            "vidsrc.in",
            "vidsrc.pm",
            "vidsrc.net",
            "vidsrc.rip",
            "vidsrc.icu",
        ]
    ):
        return decrypt_vidsrc(embed_link, session)
    if "vidlink.pro" in embed_link:
        return decrypt_vidlink(embed_link, session)
    if "embed.su" in embed_link:
        return decrypt_embed_su(embed_link, session)
    if any(domain in embed_link for domain in ["multiembed.mov", "superembeds"]):
        return decrypt_multiembed(embed_link, session)
    if any(
        domain in embed_link
        for domain in [
            "videostr.net",
            "streameeeeee.site",
            "streamaaa.top",
            "megacloud.",
        ]
    ):
        return decrypt_megacloud(embed_link, session)
    return decrypt_generic(embed_link, session)


def decrypt_vidsrc(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch vidsrc page")
    body = resp.text
    re_cloud = re.compile(r'src="//cloudnestra\.com/rcp/([^"]+)"')
    match = re_cloud.search(body)
    if not match:
        return "", [], "", RuntimeError("could not find cloudnestra iframe")
    hash_ = match.group(1)
    cloud_url = "https://cloudnestra.com/rcp/" + hash_
    headers["Referer"] = url_str
    resp = client.get(cloud_url, headers=headers)
    body = resp.text
    re_pro = re.compile(r"src:\s*'/prorcp/([^']+)'")
    match = re_pro.search(body)
    if not match:
        return "", [], "", RuntimeError("could not find prorcp iframe")
    pro_url = "https://cloudnestra.com/prorcp/" + match.group(1)
    headers["Referer"] = "https://cloudnestra.com/"
    resp = client.get(pro_url, headers=headers)
    body = resp.text
    re_file = re.compile(r'file:\s*[](https://[^"]+)"')
    match = re_file.search(body)
    if not match:
        return "", [], "", RuntimeError("could not find m3u8 file")
    raw_m3u8 = match.group(1)
    final_url = raw_m3u8
    placeholders = ["{v1}", "{v2}", "{v3}", "{v4}"]
    for p in placeholders:
        final_url = final_url.replace(p, "cloudnestra.com")
    if " or " in final_url:
        final_url = final_url.split(" or ")[0]
    if not final_url.endswith(".m3u8"):
        return "", [], "", RuntimeError(f"extracted url is not m3u8: {final_url}")
    subs = []
    parsed_url = urlparse(url_str)
    sub_url = f"{parsed_url.scheme}://{parsed_url.netloc}/ajax/embed/episode/{hash_}/subtitles"
    sub_headers = {
        "User-Agent": headers["User-Agent"],
        "Referer": url_str,
        "X-Requested-With": "XMLHttpRequest",
    }
    sub_resp = client.get(sub_url, headers=sub_headers)
    if sub_resp.status_code == 200:
        tracks = sub_resp.json()
        for track in tracks:
            label = track.get("label", "").lower()
            if "english" in label or " eng" in label or label == "eng":
                subs.append(track["file"])
    return final_url, subs, "https://cloudnestra.com/", None


def decrypt_vidlink(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    re_ = re.compile(r"/(movie|tv)/([^/?#]+)")
    matches = re_.search(url_str)
    if not matches:
        return "", [], "", RuntimeError("could not parse vidlink url")
    tmdb_id = matches.group(2)
    sub_url = f"https://vidlink.pro/api/subtitles/{tmdb_id}"
    resp = client.get(sub_url)
    subs = []
    if resp.status_code == 200:
        tracks = resp.json()
        for t in tracks:
            label = t.get("label", "").lower()
            if "english" in label or " eng" in label or label == "eng":
                subs.append(t["url"])
    video_link, _, referer, err = decrypt_vidlink_stream(url_str, tmdb_id, client)
    return video_link, subs, referer, err


def decrypt_vidlink_stream(
    url_str: str, tmdb_id: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    key_hex = "2de6e6ea13a9df9503b11a6117fd7e51941e04a0c223dfeacfe8a1dbb6c52783"
    key = bytes.fromhex(key_hex)
    encrypted_id = aes_encrypt(tmdb_id, key)
    encoded_id = base64.b64encode(encrypted_id.encode()).decode()
    api_url = f"https://vidlink.pro/api/b/movie/{encoded_id}"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
        "Referer": url_str,
    }
    resp = client.get(api_url, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch vidlink api")
    body = resp.text
    parts = body.split(":")
    if len(parts) != 2:
        return decrypt_generic(url_str, client)
    iv = bytes.fromhex(parts[0])
    encrypted = bytes.fromhex(parts[1])
    decrypted = aes_decrypt_cbc(encrypted, key, iv)
    data = json.loads(decrypted)
    if "playlist" in data and data["playlist"]:
        return data["playlist"], [], "https://vidlink.pro/", None
    sources = data.get("sources", [])
    for src in sources:
        if ".m3u8" in src.get("file", ""):
            return src["file"], [], "https://vidlink.pro/", None
    return "", [], "", RuntimeError("no m3u8 found in vidlink response")


def aes_encrypt(plaintext: str, key: bytes) -> str:
    key = key[:32]
    backend = default_backend()
    iv = bytes(range(16))
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=backend)
    encryptor = cipher.encryptor()
    padded = pkcs7_pad(plaintext.encode())
    ciphertext = encryptor.update(padded) + encryptor.finalize()
    return iv.hex() + ":" + ciphertext.hex()


def aes_decrypt_cbc(ciphertext: bytes, key: bytes, iv: bytes) -> bytes:
    key = key[:32]
    backend = default_backend()
    cipher = Cipher(algorithms.AES(key), modes.CBC(iv), backend=backend)
    decryptor = cipher.decryptor()
    plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    return pkcs7_unpad(plaintext)


def pkcs7_pad(data: bytes, block_size: int = 16) -> bytes:
    padding = block_size - len(data) % block_size
    return data + bytes([padding]) * padding


def pkcs7_unpad(data: bytes) -> bytes:
    unpadding = data[-1]
    return data[:-unpadding]


def decrypt_megacloud(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    parsed_url = urlparse(url_str)
    referer = f"{parsed_url.scheme}://{parsed_url.netloc}/"
    video_id = parsed_url.path.rsplit("/", 1)[-1].split("?")[0]
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": referer,
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch megacloud page")
    body = resp.text
    client_key = extract_megacloud_client_key(body)
    if not client_key:
        return (
            "",
            [],
            "",
            RuntimeError("could not extract client key from megacloud page"),
        )
    key_urls = [
        "https://raw.githubusercontent.com/yogesh-hacker/MegacloudKeys/refs/heads/main/keys.json",
        "https://raw.githubusercontent.com/itzzzme/megacloud-keys/refs/heads/main/key.txt",
    ]
    megacloud_key = ""
    for key_url in key_urls:
        key_resp = client.get(key_url)
        if key_resp.status_code != 200:
            continue
        key_body = key_resp.text
        if ".json" in key_url:
            try:
                keys = json.loads(key_body)
                if "mega" in keys and keys["mega"]:
                    megacloud_key = keys["mega"]
                    break
            except:
                continue
        else:
            megacloud_key = key_body.strip()
            if megacloud_key:
                break
    if not megacloud_key:
        return "", [], "", RuntimeError("could not fetch megacloud key")
    api_url = f"{parsed_url.scheme}://{parsed_url.netloc}/embed-1/v3/e-1/getSources?id={video_id}&_k={client_key}"
    api_headers = {
        "User-Agent": headers["User-Agent"],
        "Referer": url_str,
        "X-Requested-With": "XMLHttpRequest",
        "Accept": "application/json",
    }
    api_resp = client.get(api_url, headers=api_headers)
    if api_resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch megacloud api")
    data = api_resp.json()
    sources = data["sources"]
    encrypted = data.get("encrypted", False)
    if encrypted:
        if not isinstance(sources, str):
            return "", [], "", RuntimeError("encrypted sources is not a string")
        decrypted = decrypt_megacloud_src(sources, client_key, megacloud_key)
        sources = json.loads(decrypted)
    subs = []
    tracks = data.get("tracks", [])
    for track in tracks:
        if track.get("kind") in ["captions", "subtitles"]:
            label = track.get("label", "").lower()
            if "english" in label or "eng" in label:
                subs.append(track["file"])
    for src in sources:
        if ".m3u8" in src.get("file", ""):
            return src["file"], subs, referer, None
    if sources and sources[0].get("file"):
        return sources[0]["file"], subs, referer, None
    return "", [], "", RuntimeError("no m3u8 source found")


def extract_megacloud_client_key(html: str) -> str:
    patterns = [
        r'<meta\s+name="_gg_fb"\s+content="([^"]+)"',
        r'window\._xy_ws\s*=\s*"([^"]+)"',
        r"window\._xy_ws\s*=\s*'([^']+)'",
        r"<!--\s*_is_th:([0-9a-zA-Z]+)\s+-->",
        r'<div[^>]+data-dpi="([^"]+)"',
    ]
    for pattern in patterns:
        match = re.search(pattern, html)
        if match:
            return match.group(1)
    lk_db_re = re.compile(
        r'window\._lk_db\s*=\s*\{[^}]*x:\s*"([^"]+)"[^}]*y:\s*"([^"]+)"[^}]*z:\s*"([^"]+)"[^}]*\}'
    )
    match = lk_db_re.search(html)
    if match:
        return match.group(1) + match.group(2) + match.group(3)
    return ""


def decrypt_megacloud_src(src: str, client_key: str, megacloud_key: str) -> str:
    try:
        dec_src = base64.b64decode(src)
    except:
        dec_src = base64.urlsafe_b64decode(src)
    char_array = [chr(32 + i) for i in range(95)]
    gen_key = megacloud_keygen(megacloud_key, client_key)
    for layer in range(3, 0, -1):
        layer_key = gen_key + str(layer)
        dec_src_str = dec_src.decode(errors="ignore")
        dec_src_str = seed_shift(dec_src_str, layer_key, char_array)
        dec_src_str = columnar_cipher_decrypt(dec_src_str, layer_key)
        dec_src_str = substitution_decrypt(dec_src_str, layer_key, char_array)
        dec_src = dec_src_str.encode()
    result = dec_src.decode(errors="ignore")
    if len(result) < 4:
        return result
    data_len = 0
    for i in range(4):
        data_len = data_len * 10 + int(result[i])
    return result[4 : 4 + data_len]


def megacloud_keygen(megacloud_key: str, client_key: str) -> str:
    temp_key = megacloud_key + client_key
    hash_val = 0
    for c in temp_key:
        hash_val = ord(c) + hash_val * 31 + (hash_val << 7) - hash_val
    xored = [chr(ord(c) ^ 247) for c in temp_key]
    pivot = (hash_val % len(temp_key)) + 5
    if pivot > len(xored):
        pivot %= len(xored)
    shifted = "".join(xored[pivot:]) + "".join(xored[:pivot])
    leaf_str = reverse_string(client_key)
    return_key = ""
    max_len = max(len(shifted), len(leaf_str))
    for i in range(max_len):
        if i < len(shifted):
            return_key += shifted[i]
        if i < len(leaf_str):
            return_key += leaf_str[i]
    key_len = 96 + (hash_val % 33)
    if key_len > len(return_key):
        key_len = len(return_key)
    return_key = return_key[:key_len]
    normalized = "".join(chr((ord(c) % 95) + 32) for c in return_key)
    return normalized


def seed_shift(src: str, key: str, char_array: list[str]) -> str:
    seed = hash_key(key)
    result = ""
    for char in src:
        try:
            idx = char_array.index(char)
        except ValueError:
            result += char
            continue
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        rand_num = seed % 95
        new_idx = (idx - rand_num + 95) % 95
        result += char_array[new_idx]
    return result


def columnar_cipher_decrypt(src: str, key: str) -> str:
    col_count = len(key)
    row_count = (len(src) + col_count - 1) // col_count
    key_map = sorted([(key[i], i) for i in range(col_count)])
    grid = [[""] * col_count for _ in range(row_count)]
    src_idx = 0
    for _, col_idx in key_map:
        for r in range(row_count):
            if src_idx < len(src):
                grid[r][col_idx] = src[src_idx]
                src_idx += 1
    result = ""
    for r in range(row_count):
        for c in range(col_count):
            if grid[r][c]:
                result += grid[r][c]
    return result


def substitution_decrypt(src: str, key: str, char_array: list[str]) -> str:
    shuffled = seed_shuffle(char_array, key)
    char_map = dict(zip(shuffled, char_array))
    result = ""
    for char in src:
        result += char_map.get(char, char)
    return result


def seed_shuffle(arr: list[str], key: str) -> list[str]:
    result = arr[:]
    seed = hash_key(key)
    for i in range(len(result) - 1, 0, -1):
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        j = seed % (i + 1)
        result[i], result[j] = result[j], result[i]
    return result


def hash_key(key: str) -> int:
    hash_val = 0
    for c in key:
        hash_val = (hash_val * 31 + ord(c)) & 0xFFFFFFFF
    return hash_val


def decrypt_megacloud_from_page(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    parsed_url = urlparse(url_str)
    referer = f"{parsed_url.scheme}://{parsed_url.netloc}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": referer,
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch megacloud page")
    body = resp.text
    source_re = re.compile(r'source:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    match = source_re.search(body)
    if match:
        return match.group(1), [], referer, None
    file_re = re.compile(r'file:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    match = file_re.search(body)
    if match:
        return match.group(1), [], referer, None
    src_re = re.compile(r'[\'"]([^\'"]*\.m3u8[^\'"]*)[\'"]')
    match = src_re.search(body)
    if match:
        return match.group(1), [], referer, None
    return "", [], "", RuntimeError("could not extract m3u8 from megacloud page")


def decrypt_megacloud_aes(encrypted: str, key: str) -> str:
    try:
        ciphertext = base64.b64decode(encrypted)
    except:
        ciphertext = base64.urlsafe_b64decode(encrypted)
    key_bytes = key.encode()
    if len(ciphertext) < 16:
        raise ValueError("ciphertext too short")
    if ciphertext.startswith(b"Salted__"):
        salt = ciphertext[8:16]
        password = key_bytes + salt
        md5_hashes = []
        digest = password
        for _ in range(3):
            hash_ = hashlib.md5(digest).digest()
            md5_hashes.append(hash_)
            digest = hash_ + password
        final_key = md5_hashes[0] + md5_hashes[1]
        iv = md5_hashes[2]
        ciphertext = ciphertext[16:]
        backend = default_backend()
        cipher = Cipher(algorithms.AES(final_key), modes.CBC(iv), backend=backend)
        decryptor = cipher.decryptor()
        plaintext = decryptor.update(ciphertext) + decryptor.finalize()
        plaintext = pkcs7_unpad(plaintext)
        return plaintext.decode()
    backend = default_backend()
    iv = ciphertext[:16]
    ciphertext = ciphertext[16:]
    cipher = Cipher(algorithms.AES(key_bytes), modes.CBC(iv), backend=backend)
    decryptor = cipher.decryptor()
    plaintext = decryptor.update(ciphertext) + decryptor.finalize()
    plaintext = pkcs7_unpad(plaintext)
    return plaintext.decode()


def decrypt_embed_su(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": "https://embed.su/",
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch embed.su page")
    body = resp.text
    re_ = re.compile(
        r"window\.vConfig\s*=\s*JSON\.parse\(atob\(['\"]([A-Za-z0-9+/=]+)['\"]\)\)"
    )
    match = re_.search(body)
    if not match:
        return "", [], "", RuntimeError("could not find vConfig in embed.su page")
    config_json_b64 = match.group(1)
    config_json = base64.b64decode(config_json_b64).decode()
    config = json.loads(config_json)
    hash_ = config.get("hash")
    if not hash_:
        return "", [], "", RuntimeError("no hash found in vConfig")
    parts = hash_.split(".")
    if len(parts) != 2:
        return "", [], "", RuntimeError("invalid hash format")
    try:
        decoded1 = base64.b64decode(parts[0])
    except:
        decoded1 = base64.urlsafe_b64decode(parts[0])
    try:
        decoded2 = base64.b64decode(parts[1])
    except:
        decoded2 = base64.urlsafe_b64decode(parts[1])
    part1 = decoded1.decode()
    part2 = decoded2.decode()
    part1_rev = reverse_string(part1)
    part2_rev = reverse_string(part2)
    combined = part1_rev + part2_rev
    try:
        server_hash_bytes = base64.b64decode(combined)
    except:
        server_hash_bytes = base64.urlsafe_b64decode(combined)
    server_hash = server_hash_bytes.decode()
    server_parts = server_hash.split(".")
    if len(server_parts) < 1:
        return "", [], "", RuntimeError("invalid server hash format")
    api_hash = server_parts[0]
    api_url = f"https://embed.su/api/e/{api_hash}"
    api_headers = {"User-Agent": headers["User-Agent"], "Referer": url_str}
    api_resp = client.get(api_url, headers=api_headers)
    if api_resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch embed.su api")
    api_data = api_resp.json()
    source = api_data.get("source")
    subtitles = api_data.get("subtitles", [])
    subs = []
    for sub in subtitles:
        label = sub.get("label", "").lower()
        if "english" in label or "eng" in label:
            subs.append(sub["file"])
    return source, subs, "https://embed.su/", None


def decrypt_multiembed(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    parsed_url = urlparse(url_str)
    referer = f"{parsed_url.scheme}://{parsed_url.netloc}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": referer,
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch multiembed page")
    body = resp.text
    hunter_re = re.compile(
        r"eval\(function\(h,u,n,t,e,r\).*?\}\('(.+?)',\s*(\d+),\s*'(.+?)',\s*(\d+),\s*(\d+),\s*(\d+)\)"
    )
    match = hunter_re.search(body)
    if match:
        encoded = match.group(1)
        separator = int(match.group(2))
        charset = match.group(3)
        offset = int(match.group(4))
        base1 = int(match.group(5))
        base2 = int(match.group(6))  # Note: base2 is unused in the original logic
        decoded = hunter_decode(encoded, separator, charset, offset, base1, base2)
        file_re = re.compile(r'file:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
        file_match = file_re.search(decoded)
        if file_match:
            return file_match.group(1), [], referer, None
    source_re = re.compile(r'source:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    source_match = source_re.search(body)
    if source_match:
        return source_match.group(1), [], referer, None
    file_re = re.compile(r'["\']([^"\']*\.m3u8[^"\']*)["\']')
    file_match = file_re.search(body)
    if file_match:
        return file_match.group(1), [], referer, None
    return "", [], "", RuntimeError("could not extract m3u8 from multiembed")


def hunter_decode(
    encoded: str, separator: int, charset: str, offset: int, base1: int, base2: int
) -> str:
    result = ""
    chars = encoded.split(chr(separator))
    for c in chars:
        if not c:
            continue
        val = 0
        for ch in c:
            idx = charset.find(ch)
            if idx >= 0:
                val = val * base1 + idx
        val -= offset
        if 0 < val < 0x110000:
            result += chr(val)
    return result


def decrypt_generic(
    url_str: str, client: requests.Session
) -> tuple[str, list[str], str, Exception | None]:
    parsed_url = urlparse(url_str)
    referer = f"{parsed_url.scheme}://{parsed_url.netloc}/"
    headers = {
        "User-Agent": "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
        "Referer": referer,
    }
    resp = client.get(url_str, headers=headers)
    if resp.status_code != 200:
        return "", [], "", RuntimeError("Failed to fetch generic page")
    body = resp.text
    source_re = re.compile(r'source:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    match = source_re.search(body)
    if match:
        return match.group(1), [], referer, None
    file_re = re.compile(r'file:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    match = file_re.search(body)
    if match:
        return match.group(1), [], referer, None
    src_re = re.compile(r'src:\s*[\'"]([^\'"]+\.m3u8[^\'"]*)[\'"]')
    match = src_re.search(body)
    if match:
        return match.group(1), [], referer, None
    hls_re = re.compile(r'[\'"]([^\'"]*\.m3u8[^\'"]*)[\'"]')
    match = hls_re.search(body)
    if match:
        return match.group(1), [], referer, None
    return "", [], "", RuntimeError("could not extract m3u8 from generic embed")


def reverse_string(s: str) -> str:
    return s[::-1]


if __name__ == "__main__":
    embed_link = "https://streameeeeee.site/embed-1/v3/e-1/fdNocsz7Ej6O?z="  # Replace with a valid link
    m3u8_url, subs, referer, err = decrypt_stream(embed_link)
    if err:
        print(f"Error: {err}")
    else:
        print(f"Decrypted m3u8 URL: {m3u8_url}")
        print(f"Subtitles: {subs}")
        print(f"Referer: {referer}")
