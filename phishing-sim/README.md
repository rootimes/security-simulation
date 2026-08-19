# 內部社交工程演練 — 模擬登入頁

**僅供已取得書面授權的內部資安意識演練使用。**

## 執行

本機：
```bash
pip install -r requirements.txt
python app.py            # http://localhost:5000
```

Docker：
```bash
docker build -t phishing-sim .
docker run -p 5000:5000 -v "$(pwd)/events.csv:/app/events.csv" phishing-sim
```

映射到系統 80/443：
```bash
docker build -t phishing-sim .
docker run -d -p 80:5000 -p 443:5000 -v "$(pwd)/events.csv:/app/events.csv" phishing-sim
```
注意：容器內僅 gunicorn 提供明文 HTTP,無 TLS。443 埠映射後仍只收 HTTP,`https://` 會失敗;要真的用 443 需自行在前面加反向代理（nginx/caddy）做 TLS termination。

## 行為
- `/` 顯示模擬 Microsoft 風格登入頁,表單提交到本機後端,不連接任何真實 Microsoft 端點
- `/login` 記錄事件到 `events.csv`(時間、IP、UA、email、是否輸入密碼、密碼字元數),**不儲存明文密碼**
- 提交後導向 `/education` 揭露頁,立即告知這是演練並附資安提醒

## 部署前必查
- [ ] 已取得書面授權(範圍、目標名單、期間)
- [ ] 僅部署於內部網路 / 演練用網域,不對外公開、不索引
- [ ] 寄信管道(如需要)僅寄給演練名單內對象,附退出/回報機制
- [ ] `events.csv` 存取權限限縮,演練結束後依政策銷毀
- [ ] 若需寄送誘餌信,信件與網域不冒用真實第三方品牌商標超出教育合理使用範圍
- [ ] 演練結束後統一對受測者說明與教育,而非究責
