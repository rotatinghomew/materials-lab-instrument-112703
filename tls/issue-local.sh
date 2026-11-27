#!/bin/sh
# 仅为本地演练生成短期 CA 和端点证书，目标目录必须尚不存在。
set -eu
umask 077
dir=${1:?请指定新的输出目录}
mkdir "$dir"
cd "$dir"
openssl req -x509 -newkey rsa:2048 -nodes -days 365 -keyout ca.key -out ca.crt \
  -subj "/CN=Materials Bench Local CA" 2>/dev/null
for device in master backup other bench; do
  purpose=sslclient
  usage=clientAuth
  if [ "$device" = bench ]; then
    purpose=sslserver
    usage=serverAuth
  fi
  printf 'extendedKeyUsage=%s\nsubjectAltName=DNS:%s.local\n' "$usage" "$device" > client.ext
  openssl req -new -newkey rsa:2048 -nodes -keyout "$device.key" -out "$device.csr" \
    -subj "/CN=$device.local" 2>/dev/null
  openssl x509 -req -in "$device.csr" -CA ca.crt -CAkey ca.key -CAcreateserial \
    -days 365 -extfile client.ext -out "$device.crt" 2>/dev/null
  openssl verify -purpose "$purpose" -CAfile ca.crt "$device.crt"
done
rm ca.key ca.srl ./*.csr client.ext
