import requests
import pandas as pd
import io
import re

# ---- Step 0: Fetch Data from API & Load into DataFrame ----

api_url = "https://bfhldevapigw.healthrx.co.in/memgraph-visualization/get-dataset"
response = requests.get(api_url)
api_data = response.json()
drive_url = api_data["data"]["url"]
print("Drive URL:", drive_url)

# Automatically download the PDF from the Google Drive URL
import re
file_id_match = re.search(r'd/([a-zA-Z0-9_-]+)', drive_url)
file_id = file_id_match.group(1) if file_id_match else None

if file_id:
    download_url = f'https://drive.google.com/uc?id={file_id}&export=download'
    pdf_response = requests.get(download_url)
    with open('sales_data.pdf', 'wb') as f:
        f.write(pdf_response.content)
    print("Downloaded PDF successfully.")

# Extract the tabular data programmatically using pdfplumber
import pdfplumber

extracted_data = []
try:
    with pdfplumber.open("sales_data.pdf") as pdf:
        for page in pdf.pages:
            table = page.extract_table()
            if table:
                extracted_data.extend(table)
except Exception as e:
    print(f"Error extracting PDF: {e}")

# Populate the DataFrame dynamically from the extracted PDF data
if extracted_data and len(extracted_data) > 1:
    # The first row of the first table should be the header
    header = extracted_data[0]
    # Filter out repeated headers if present on subsequent pages
    data = [row for row in extracted_data if row != header]
    df = pd.DataFrame(data, columns=header)
    # Clean column names to match existing logic
    df.columns = [str(c).strip().lower().replace(" ", "_") for c in df.columns]
else:
    print("Warning: Programmatic extraction yielded no data (PDF might be image-based).")
    df = pd.DataFrame(columns=["order_id","customer_id","order_date","product","category",
                               "quantity","price_per_unit","region","delivery_status"])

# Step 4: Data Transformation
df["order_date"] = pd.to_datetime(df["order_date"])
df["quantity"] = pd.to_numeric(df["quantity"])
df["price_per_unit"] = pd.to_numeric(df["price_per_unit"])
df["total_sales"] = df["quantity"] * df["price_per_unit"]

print(df.head(10))
print(f"\nShape: {df.shape}")

# ---- Q1 ----
delivered = df[df["delivery_status"] == "Delivered"]
elec_north = delivered[(delivered["category"] == "Electronics") & (delivered["region"] == "North")]["total_sales"].sum()
furn_south = delivered[(delivered["category"] == "Furniture") & (delivered["region"] == "South")]["total_sales"].sum()
q1 = int(elec_north - furn_south)
print(f"\nQ1: {q1}")

# ---- Q2 ----
q2 = int(df[df["customer_id"] == "C001"].shape[0])
print(f"Q2: {q2}")

# ---- Q3 ----
elec_df = df[df["category"] == "Electronics"]
q3 = str(elec_df.loc[elec_df["price_per_unit"].idxmax(), "product"]) if not elec_df.empty else ""
print(f"Q3: {q3}")

# ---- Q4 ----
may_orders = df[(df["order_date"].dt.month == 5) & (df["order_date"].dt.year == 2024)]
q4 = round(float(may_orders["quantity"].mean()), 2) if not may_orders.empty else 0.0
print(f"Q4: {q4}")

# ---- Q5 ----
def q5_function(nums, k):
    prefix_sum = 0
    sum_index = {}
    max_len = 0
    for i in range(len(nums)):
        prefix_sum += nums[i]
        if prefix_sum == k:
            max_len = i + 1
        if (prefix_sum - k) in sum_index:
            max_len = max(max_len, i - sum_index[prefix_sum - k])
        if prefix_sum not in sum_index:
            sum_index[prefix_sum] = i
    return max_len

print(f"\nQ5 tests:")
print(q5_function([1, -1, 5, -2, 3], 3))
print(q5_function([-2, -1, 2, 1], 1))
print(q5_function([1, 2, 3, -3, 4], 3))
print(q5_function([5, -1, 2, 3, -2, 2], 4))

q5 = q5_function(
    nums=[1 if i*i == 0 or (i - (7 - 1))**2 == 0 else 0 for i in range(7)],
    k=2
)
print(f"Q5 (cell 16): {q5}")

# ---- Section 2: SQL ----
students_data = [
    [1, 'Alice', 'CSE', '85', '2024-03-01', '21'],
    [2, 'Bob', 'ECE', '78', '2024-03-02', '22'],
    [3, 'Charlie', 'ece ', '92*', '2024-03-01', 'twenty'],
    [4, 'David', 'ME', 'AB', '2024/03/03', '23'],
    [5, 'Eva', 'ECE', '-', '2024-03-02', None],
    [6, 'Frank', ' CSE', '75', '03-04-2024', '24'],
    [7, 'Grace', 'Mechanical', '90', '2024-03-03', '25'],
    [8, 'Hannah', 'ECE', '92', '2024-03-02', '22'],
    [9, 'Ian', 'Computer Science', '105', '2024-03-05', '21'],
    [10, 'Julia', 'ME ', '88 ', '2024-03-03', ' 23'],
    [11, 'Kevin', 'IT', '95', '2024-03-06', '26'],
    [12, 'Laura', 'IT', None, '2024-03-06', '27'],
    [13, 'Mike', 'ECE', '85abc', '2024-03-02', 'twenty two'],
    [14, 'Nina', 'IT', '78', '2024-13-06', '28'],
    [15, 'Oscar', 'C.S.E', '85', '2024-03-01', '21'],
]
sdf = pd.DataFrame(students_data,
    columns=["student_id","name","department","marks","exam_date","age"])

# Standardize departments
def std_dept(d):
    if d is None:
        return d
    d = d.strip()
    if d.lower() in ['cse', 'c.s.e', 'computer science']:
        return 'CSE'
    if d.lower() in ['ece']:
        return 'ECE'
    if d.lower() in ['me', 'mechanical']:
        return 'ME'
    return d

sdf['department'] = sdf['department'].apply(std_dept)

# Clean marks
def clean_marks(m):
    if m is None or str(m).strip() in ['', 'AB', '-']:
        return None
    cleaned = re.sub(r'[^0-9.]', '', str(m).strip())
    if cleaned == '':
        return None
    val = float(cleaned)
    if val > 100:
        return None
    return val

sdf['marks_clean'] = sdf['marks'].apply(clean_marks)

# Clean age
def clean_age(a):
    if a is None:
        return None
    a = str(a).strip()
    try:
        return int(a)
    except ValueError:
        return None

sdf['age_clean'] = sdf['age'].apply(clean_age)

# Validate date (YYYY-MM-DD only)
def valid_date(d):
    if d is None:
        return False
    d = str(d).strip()
    if not re.match(r'^\d{4}-\d{2}-\d{2}$', d):
        return False
    try:
        pd.to_datetime(d, format='%Y-%m-%d')
        return True
    except:
        return False

sdf['valid_date'] = sdf['exam_date'].apply(valid_date)

print("\n--- Students cleaned ---")
print(sdf[['student_id','name','department','marks_clean','age_clean','valid_date']].to_string())

# Q6: Department with highest average valid marks
valid_marks_df = sdf[sdf['marks_clean'].notna()]
dept_avg = valid_marks_df.groupby('department')['marks_clean'].mean()
q6 = str(dept_avg.idxmax())
print(f"\nQ6: {q6}")
print(dept_avg)

# Q7: Student with second highest valid marks (tie-break: lower student_id)
sorted_marks = valid_marks_df.sort_values(by=['marks_clean','student_id'], ascending=[False,True])
print(f"\nSorted valid marks:\n{sorted_marks[['student_id','name','marks_clean']]}")
q7 = str(sorted_marks.iloc[1]['name'])
print(f"Q7: {q7}")

# Q8: SQL query result - department with valid age, ordered by avg age desc, dept asc, limit 1
valid_age_df = sdf[sdf['age_clean'].notna()]
dept_avg_age = valid_age_df.groupby('department')['age_clean'].mean()
dept_avg_age_sorted = dept_avg_age.reset_index()
dept_avg_age_sorted.columns = ['department', 'avg_age']
dept_avg_age_sorted = dept_avg_age_sorted.sort_values(by=['avg_age','department'], ascending=[False, True])
q8 = str(dept_avg_age_sorted.iloc[0]['department'])
print(f"\nQ8: {q8}")
print(dept_avg_age_sorted)

# Q9: How many rows raise conversion error with astype(int)?
# Plus first 4 digits of enrollment number
error_count = 0
for val in sdf['marks']:
    try:
        if val is None:
            int(val)  # will raise
        else:
            int(val)
    except:
        error_count += 1
print(f"\nQ9 errors: {error_count}")
# Need first 4 digits of enrollment number: 0827
first_4_digits = 827
q9 = error_count + first_4_digits
print(f"Q9 (with enrollment): {q9}")

# Q10: Students with valid marks AND valid age AND valid date AND dept=CSE
cse_valid = sdf[
    (sdf['marks_clean'].notna()) &
    (sdf['age_clean'].notna()) &
    (sdf['valid_date'] == True) &
    (sdf['department'] == 'CSE')
]
q10 = str(len(cse_valid))
print(f"\nQ10: {q10}")
print(cse_valid[['student_id','name','department','marks_clean','age_clean','valid_date']])

# Summary
print("\n=== FINAL ANSWERS ===")
print(f"q1 = {q1}")
print(f"q2 = {q2}")
print(f"q3 = {q3}")
print(f"q4 = {q4}")
print(f"q5 = {q5}")
print(f"q6 = {q6}")
print(f"q7 = {q7}")
print(f"q8 = {q8}")
print(f"q9 = {q9}")
print(f"q10 = {q10}")
