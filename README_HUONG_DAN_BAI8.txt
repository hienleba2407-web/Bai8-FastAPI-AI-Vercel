BAI 8 - TRIEN KHAI FASTAPI + GEMINI + SUPABASE LEN VERCEL

1. BO MA NGUON
- main.py, database.py, models.py, requirements.txt: sao chep tu bo Bài 7 da cung cap.
- templates/: giao dien Bài 7.
- vercel.json va .gitignore: hai file cau hinh them theo de Bài 8.
- .env.example: mau bien moi truong. KHONG upload file .env that len GitHub.

2. CHAY LOCAL
- Mo terminal tai thu muc nay.
- Tao moi truong ao: python -m venv .venv
- Kich hoat PowerShell: .\.venv\Scripts\Activate.ps1
- Cai thu vien: pip install -r requirements.txt
- Copy .env.example thanh .env, sau do dien DATABASE_URL Supabase (Transaction Pooler :6543),
  LLM_API_KEY va LLM_MODEL theo tai khoan cua ban.
- Chay: fastapi dev main.py
- Mo: http://127.0.0.1:8000/

3. SUPABASE
- Tao project PostgreSQL o region Singapore.
- Lay Connection string theo Transaction Pooler, port 6543.
- Thay YOUR_POOLER_HOST, PROJECT_REF, YOUR_PASSWORD trong DATABASE_URL.
- Mat khau co ky tu dac biet can URL-encode dung cach; de lam theo bai, nen dat mat khau chi gom chu va so.
- Khong chia se .env, API key hoac mat khau.

4. GITHUB
- Tao repository rong ten fastapi-ai-bai8.
- Tai terminal tai thu muc nay:
  git init
  git status
- Kiem tra .env va .venv KHONG xuat hien trong danh sach.
- Sau do:
  git add .
  git commit -m "Bai 8: Deploy FastAPI AI"
  git branch -M main
  git remote add origin https://github.com/USERNAME/fastapi-ai-bai8.git
  git push -u origin main
- Thay USERNAME bang ten GitHub cua ban.

5. VERCEL
- Dang nhap Vercel bang GitHub, Import repository fastapi-ai-bai8.
- Framework Preset: Other; Root Directory: ./.
- Them Environment Variables cho Production (va Preview neu can):
  DATABASE_URL = chuoi Supabase Transaction Pooler :6543
  LLM_API_KEY = Gemini API key
  LLM_MODEL = gemini-2.5-flash
- Bam Deploy.

6. KIEM THU
- Mo URL .vercel.app, gui mot doan van ban.
- Kiem tra trang /tasks/{id}, trang tu refresh moi 3 giay khi running.
- Trong Supabase Table Editor, kiem tra bang summary_tasks.
- Neu loi, xem Vercel > Project > Logs va gui log loi (che thong tin bi mat).

LUU Y
- File .env that KHONG duoc dua vao ZIP/GitHub.
- Code Bài 7 duoc giu nguyen; Bài 8 chi them vercel.json va .gitignore theo de.
- Vercel Serverless co gioi han thoi gian va BackgroundTasks khong phai hang doi ben vung.
  Voi bai thuc hanh, gui van ban vua phai va kiem tra task ngay sau khi gui.
