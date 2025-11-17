from flask import Flask, render_template, request, redirect, url_for, flash, send_file
from staff_return_tracker import StaffReturnTracker
import os
import pandas as pd
from datetime import datetime

app = Flask(__name__)
app.secret_key = os.environ.get('FLASK_SECRET', 'dev-secret')

# Initialize tracker (reuses CSV files in repo root)
tracker = StaffReturnTracker()

@app.route('/')
def dashboard():
    stats = tracker.get_summary_stats()
    dept_stats = tracker.get_department_stats().to_dict(orient='records')
    unpaid = tracker.get_unpaid_list().to_dict(orient='records')
    recent = tracker.get_recent_payments(limit=10).to_dict(orient='records')
    return render_template('dashboard.html', stats=stats, dept_stats=dept_stats, unpaid=unpaid, recent=recent)

@app.route('/record', methods=['GET','POST'])
def record_payment():
    if request.method == 'POST':
        try:
            emp_no = int(request.form['emp_no'])
            date_paid = request.form.get('date_paid') or None
            received_by = request.form.get('received_by') or 'Treasurer'
            notes = request.form.get('notes') or ''

            success, message = tracker.record_payment(emp_no, 5000, date_paid, received_by, notes)
            if success:
                flash(message, 'success')
            else:
                flash(message, 'warning')
        except ValueError:
            flash('Please enter a valid employee number', 'danger')
        return redirect(url_for('record_payment'))

    # GET: show form and a short staff lookup table
    staff = tracker.staff_df.to_dict(orient='records')
    return render_template('record.html', staff=staff)


@app.route('/upload', methods=['GET', 'POST'])
def upload_staff():
    if request.method == 'POST':
        f = request.files.get('file')
        if not f or f.filename == '':
            flash('No file selected', 'danger')
            return redirect(url_for('upload_staff'))

        try:
            filename = f.filename.lower()
            # read into pandas
            if filename.endswith('.csv'):
                df = pd.read_csv(f)
            elif filename.endswith(('.xls', '.xlsx')):
                df = pd.read_excel(f)
            else:
                flash('Unsupported file type. Upload CSV or Excel.', 'danger')
                return redirect(url_for('upload_staff'))

            # minimal validation: require Emp. No. and Full Name
            if 'Emp. No.' not in df.columns or 'Full Name' not in df.columns:
                flash('File must include at least columns: "Emp. No." and "Full Name"', 'danger')
                return redirect(url_for('upload_staff'))

            # Normalize and prepare rows to append
            existing = set(tracker.staff_df['Emp. No.'].tolist())
            to_add = []
            next_no = int(tracker.staff_df['No.'].max()) + 1 if len(tracker.staff_df) > 0 else 1
            for _, row in df.iterrows():
                try:
                    emp_no = int(row['Emp. No.'])
                except Exception:
                    # skip rows without valid emp no
                    continue

                if emp_no in existing:
                    continue

                full_name = str(row.get('Full Name', '')).strip()
                first = row.get('First Name') if 'First Name' in df.columns else ''
                surname = row.get('Surname') if 'Surname' in df.columns else ''
                gender = row.get('Gender') if 'Gender' in df.columns else ''
                dept = row.get('Department') if 'Department' in df.columns else ''
                status = row.get('Status') if 'Status' in df.columns else 'Active'

                to_add.append({
                    'No.': next_no,
                    'Emp. No.': emp_no,
                    'Full Name': full_name,
                    'First Name': first if pd.notna(first) else '',
                    'Surname': surname if pd.notna(surname) else '',
                    'Gender': gender if pd.notna(gender) else '',
                    'Department': dept if pd.notna(dept) else '',
                    'Status': status if pd.notna(status) else 'Active',
                    'Monthly Obligation (MWK)': 5000,
                    'Date Added': datetime.now().strftime('%Y-%m-%d')
                })
                existing.add(emp_no)
                next_no += 1

            if len(to_add) == 0:
                flash('No new staff rows found to add (duplicates or invalid rows).', 'warning')
                return redirect(url_for('upload_staff'))

            # append to CSV
            add_df = pd.DataFrame(to_add)
            out_df = pd.concat([tracker.staff_df, add_df], ignore_index=True)
            out_df.to_csv('staff_master_list.csv', index=False)

            # reload tracker data
            tracker.staff_df = tracker.load_staff_data()

            flash(f'Added {len(to_add)} new staff members.', 'success')
            return redirect(url_for('staff_directory'))

        except Exception as e:
            flash(f'Error processing file: {e}', 'danger')
            return redirect(url_for('upload_staff'))

    return render_template('upload.html')

@app.route('/unpaid')
def unpaid_list():
    unpaid = tracker.get_unpaid_list().to_dict(orient='records')
    return render_template('unpaid.html', unpaid=unpaid)

@app.route('/staff')
def staff_directory():
    q = request.args.get('q', '').strip()
    staff_df = tracker.staff_df
    if q:
        q_lower = q.lower()
        staff_df = staff_df[
            staff_df['Full Name'].str.lower().str.contains(q_lower) |
            staff_df['Department'].str.lower().str.contains(q_lower) |
            staff_df['Emp. No.'].astype(str).str.contains(q)
        ]
    staff = staff_df.to_dict(orient='records')
    return render_template('staff.html', staff=staff, q=q)


@app.route('/staff/edit/<int:emp_no>', methods=['GET', 'POST'])
def edit_staff(emp_no):
    staff_row = tracker.staff_df[tracker.staff_df['Emp. No.'] == emp_no]
    if staff_row.empty:
        flash('Staff member not found.', 'danger')
        return redirect(url_for('staff_directory'))

    staff_info = staff_row.iloc[0].to_dict()
    if request.method == 'POST':
        # Get form data
        fields = ['Full Name', 'First Name', 'Surname', 'Gender', 'Department', 'Status', 'Monthly Obligation (MWK)']
        for f in fields:
            val = request.form.get(f.replace(' ', '_').lower(), '')
            staff_info[f] = val
        # Update DataFrame
        idx = tracker.staff_df[tracker.staff_df['Emp. No.'] == emp_no].index[0]
        for f in fields:
            tracker.staff_df.at[idx, f] = staff_info[f]
        # Save
        tracker.staff_df.to_csv('staff_master_list.csv', index=False)
        flash('Staff details updated.', 'success')
        return redirect(url_for('staff_directory'))
    return render_template('edit_staff.html', staff=staff_info)

@app.route('/export')
def export_data():
    ok, message = tracker.export_all_data()
    if not ok:
        flash(message, 'danger')
        return redirect(url_for('dashboard'))

    # send file if exists
    fname = 'Staff_Return_Export.xlsx'
    if os.path.exists(fname):
        return send_file(fname, as_attachment=True)
    else:
        flash('Export completed but file not found', 'warning')
        return redirect(url_for('dashboard'))

if __name__ == '__main__':
    # Run dev server on port 5000
    app.run(host='0.0.0.0', port=5000, debug=True)
