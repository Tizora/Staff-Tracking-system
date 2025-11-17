## Features

- Dashboard: summary, department stats, recent payments, unpaid staff
- Record payment: interactive form
- Staff directory: search, edit staff details
- Upload staff: CSV/XLSX import
- Export: Excel with all data

## Staff search & edit

Use the Staff Directory page to search by name, department, or employee number. Click Edit to update staff details (name, department, status, monthly obligation, etc.).
# Staff-Tracking-system

## Run the Staff Return Tracker

Install dependencies (prefer a virtualenv):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Run the tracker:

```bash
python3 staff_return_tracker.py
```

The script will create `staff_master_list.csv` and `contributions_log.csv` on first run and can export an Excel file `Staff_Return_Export.xlsx` via the menu.

## Web app

You can also run this as a web app (Flask) that provides a browser UI.

Install dependencies (see above) and run:

```bash
FLASK_APP=app.py FLASK_ENV=development flask run --host=0.0.0.0
```

Then open your browser at `http://localhost:5000`.

### Uploading staff via browser

Use the `Upload Staff` page in the nav to upload a CSV or Excel file with new staff rows. Required columns: `Emp. No.`, `Full Name`. Optional columns: `First Name`, `Surname`, `Gender`, `Department`, `Status`.

Rows with `Emp. No.` that already exist will be ignored. After a successful upload the new rows are appended to `staff_master_list.csv`.
# staff_return_tracker.py
import pandas as pd
import numpy as np
from datetime import datetime
import os
import sys

class StaffReturnTracker:
    def __init__(self):
        self.staff_df = self.load_staff_data()
        self.contributions_df = self.load_contributions()
        self.current_month = "November 2025"
        
    def load_staff_data(self):
        """Load staff data from CSV or create if doesn't exist"""
        try:
            if os.path.exists('staff_master_list.csv'):
                return pd.read_csv('staff_master_list.csv')
            else:
                return self.create_sample_staff_data()
        except:
            return self.create_sample_staff_data()
    
    def create_sample_staff_data(self):
        """Create initial staff data"""
        staff_data = [
            # General section
            (1, 821, "Kholowa Janet", "Janet", "Kholowa", "F", "General", "Active"),
            (2, 65, "Denja Nicholas", "Nicholas", "Denja", "M", "General", "Active"),
            (3, 816, "Wingolo Alice", "Alice", "Wingolo", "F", "General", "Active"),
            
            # AUDIT section
            (4, 298, "Dossi Chrissy", "Chrissy", "Dossi", "F", "AUDIT", "Active"),
            (5, 1290, "Phangaphanga Tamandani", "Tamanda", "Phangaphanga", "M", "AUDIT", "Active"),
            (6, 848, "Chisasula Nancy K", "Nancy K", "Chisasula", "F", "AUDIT", "Active"),
            (7, 728, "Msowoya Margret", "Margaret", "Msowoya", "F", "AUDIT", "Active"),
            (8, 277, "Mangulenje Mike", "Mike", "Mangulenje", "M", "AUDIT", "Active"),
            (9, 349, "Tiyesi Peter", "Peter", "Tiyesi", "M", "AUDIT", "Active"),
            (10, 250, "Mwafulirwa Caleb D", "Caleb D", "Mwafulirwa", "M", "AUDIT", "Active"),
            
            # MTO section
            (19, 95, "Chipolo Mike", "Mike", "Chipolo", "M", "MTO", "Active"),
            (20, 195, "Mandiza Titha", "Titha", "Mandiza", "F", "MTO", "Active"),
            (26, 1346, "Chatangwa George", "George", "Chatangwa", "M", "MTO", "On Suspension"),
            
            # GCO section
            (172, 786, "Chamdimba Nancy", "Nancy", "Chamdimba", "F", "GCO", "Active"),
            (201, 1620, "Zimba Mackson", "Mackson", "Zimba", "M", "GCO", "Active")
        ]
        
        staff_list = []
        for row in staff_data:
            staff_list.append({
                'No.': row[0],
                'Emp. No.': row[1],
                'Full Name': row[2],
                'First Name': row[3],
                'Surname': row[4],
                'Gender': row[5],
                'Department': row[6],
                'Status': row[7],
                'Monthly Obligation (MWK)': 5000,
                'Date Added': datetime.now().strftime('%Y-%m-%d')
            })
        
        df = pd.DataFrame(staff_list)
        df.to_csv('staff_master_list.csv', index=False)
        return df
    
    def load_contributions(self):
        """Load contributions data from CSV or create empty"""
        try:
            if os.path.exists('contributions_log.csv'):
                return pd.read_csv('contributions_log.csv')
            else:
                return pd.DataFrame(columns=[
                    'Timestamp', 'Emp. No.', 'Full Name', 'Amount Paid (MWK)', 
                    'Month of Contribution', 'Date Paid', 'Received By', 'Notes'
                ])
        except:
            return pd.DataFrame(columns=[
                'Timestamp', 'Emp. No.', 'Full Name', 'Amount Paid (MWK)', 
                'Month of Contribution', 'Date Paid', 'Received By', 'Notes'
            ])
    
    def save_contributions(self):
        """Save contributions to CSV"""
        self.contributions_df.to_csv('contributions_log.csv', index=False)
    
    def record_payment(self, emp_no, amount=5000, date_paid=None, received_by="Treasurer", notes=""):
        """Record a new payment"""
        staff_member = self.staff_df[self.staff_df['Emp. No.'] == emp_no]
        
        if staff_member.empty:
            return False, f"❌ Employee number {emp_no} not found"
        
        staff_name = staff_member.iloc[0]['Full Name']
        
        if staff_member.iloc[0]['Status'] != 'Active':
            return False, f"⚠️ {staff_name} is not active"
        
        # Check if already paid
        existing_payment = self.contributions_df[
            (self.contributions_df['Emp. No.'] == emp_no) & 
            (self.contributions_df['Month of Contribution'] == self.current_month)
        ]
        
        if not existing_payment.empty:
            return False, f"⚠️ {staff_name} already paid for {self.current_month}"
        
        # Record payment
        new_payment = {
            'Timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'Emp. No.': emp_no,
            'Full Name': staff_name,
            'Amount Paid (MWK)': amount,
            'Month of Contribution': self.current_month,
            'Date Paid': date_paid if date_paid else datetime.now().strftime('%Y-%m-%d'),
            'Received By': received_by,
            'Notes': notes
        }
        
        self.contributions_df = pd.concat([self.contributions_df, pd.DataFrame([new_payment])], ignore_index=True)
        self.save_contributions()
        
        return True, f"✅ Payment recorded: {staff_name} - MWK {amount:,}"
    
    def get_summary_stats(self):
        """Get summary statistics"""
        active_staff = self.staff_df[self.staff_df['Status'] == 'Active']
        total_active = len(active_staff)
        
        paid_records = self.contributions_df[self.contributions_df['Month of Contribution'] == self.current_month]
        total_paid = len(paid_records)
        total_collected = paid_records['Amount Paid (MWK)'].sum()
        
        collection_rate = (total_paid / total_active * 100) if total_active > 0 else 0
        monthly_target = total_active * 5000
        
        return {
            'Month': self.current_month,
            'Total Active Staff': total_active,
            'Paid Staff': total_paid,
            'Unpaid Staff': total_active - total_paid,
            'Total Collected (MWK)': total_collected,
            'Monthly Target (MWK)': monthly_target,
            'Collection Rate': collection_rate,
            'Amount Remaining (MWK)': monthly_target - total_collected
        }
    
    def get_department_stats(self):
        """Get department-wise statistics"""
        dept_stats = []
        for dept in self.staff_df['Department'].unique():
            dept_staff = self.staff_df[
                (self.staff_df['Department'] == dept) & 
                (self.staff_df['Status'] == 'Active')
            ]
            dept_active = len(dept_staff)
            
            dept_paid = len(self.contributions_df[
                (self.contributions_df['Month of Contribution'] == self.current_month) &
                (self.contributions_df['Emp. No.'].isin(dept_staff['Emp. No.']))
            ])
            
            dept_rate = (dept_paid / dept_active * 100) if dept_active > 0 else 0
            dept_collected = dept_paid * 5000
            
            dept_stats.append({
                'Department': dept,
                'Active': dept_active,
                'Paid': dept_paid,
                'Unpaid': dept_active - dept_paid,
                'Rate': dept_rate,
                'Collected': dept_collected
            })
        
        return pd.DataFrame(dept_stats)
    
    def get_unpaid_list(self):
        """Get list of unpaid staff"""
        paid_employees = self.contributions_df[
            self.contributions_df['Month of Contribution'] == self.current_month
        ]['Emp. No.'].tolist()
        
        unpaid = self.staff_df[
            (self.staff_df['Status'] == 'Active') & 
            (~self.staff_df['Emp. No.'].isin(paid_employees))
        ][['Emp. No.', 'Full Name', 'Department']]
        
        return unpaid
    
    def get_recent_payments(self, limit=5):
        """Get recent payments"""
        return self.contributions_df[
            self.contributions_df['Month of Contribution'] == self.current_month
        ].sort_values('Timestamp', ascending=False).head(limit)
    
    def export_all_data(self):
        """Export all data to Excel"""
        try:
            with pd.ExcelWriter('Staff_Return_Export.xlsx') as writer:
                self.staff_df.to_excel(writer, sheet_name='Staff_Master_List', index=False)
                self.contributions_df.to_excel(writer, sheet_name='Contributions_Log', index=False)
                
                # Add summary sheet
                stats = self.get_summary_stats()
                summary_df = pd.DataFrame([stats])
                summary_df.to_excel(writer, sheet_name='Summary', index=False)
                
                # Add department stats
                dept_stats = self.get_department_stats()
                dept_stats.to_excel(writer, sheet_name='Department_Stats', index=False)
                
                # Add unpaid list
                unpaid = self.get_unpaid_list()
                unpaid.to_excel(writer, sheet_name='Unpaid_List', index=False)
            
            return True, "✅ All data exported to 'Staff_Return_Export.xlsx'"
        except Exception as e:
            return False, f"❌ Export error: {e}"

class TrackerInterface:
    def __init__(self, tracker):
        self.tracker = tracker
    
    def clear_screen(self):
        """Clear the terminal screen"""
        os.system('cls' if os.name == 'nt' else 'clear')
    
    def show_header(self):
        """Show system header"""
        print("=" * 60)
        print("🏢 STAFF RETURN LILONGWE - CONTRIBUTION TRACKER")
        print("=" * 60)
    
    def show_dashboard(self):
        """Display the main dashboard"""
        self.clear_screen()
        self.show_header()
        
        stats = self.tracker.get_summary_stats()
        dept_stats = self.tracker.get_department_stats()
        unpaid = self.tracker.get_unpaid_list()
        recent = self.tracker.get_recent_payments()
        
        print("📊 DASHBOARD")
        print("-" * 50)
        print(f"📅 Month: {stats['Month']}")
        print(f"👥 Active Staff: {stats['Total Active Staff']}")
        print(f"✅ Paid: {stats['Paid Staff']}")
        print(f"❌ Unpaid: {stats['Unpaid Staff']}")
        print(f"💰 Collected: MWK {stats['Total Collected (MWK)']:,}")
        print(f"🎯 Target: MWK {stats['Monthly Target (MWK)']:,}")
        print(f"📈 Collection Rate: {stats['Collection Rate']:.1f}%")
        print(f"⚖️ Remaining: MWK {stats['Amount Remaining (MWK)']:,}")
        
        print(f"\n🏢 DEPARTMENT PERFORMANCE:")
        print("-" * 40)
        for _, dept in dept_stats.iterrows():
            status_icon = "🟢" if dept['Rate'] > 75 else "🟡" if dept['Rate'] > 50 else "🔴"
            print(f"  {status_icon} {dept['Department']:15} {dept['Rate']:5.1f}% ({dept['Paid']}/{dept['Active']})")
        
        print(f"\n🕒 RECENT PAYMENTS:")
        print("-" * 40)
        if len(recent) > 0:
            for _, payment in recent.iterrows():
                print(f"  ✅ {payment['Full Name']} - {payment['Date Paid']}")
        else:
            print("  No payments recorded yet")
        
        print(f"\n📋 UNPAID STAFF ({len(unpaid)}):")
        print("-" * 40)
        if len(unpaid) > 0:
            for _, staff in unpaid.head(5).iterrows():
                print(f"  ❌ {staff['Full Name']} ({staff['Department']})")
            if len(unpaid) > 5:
                print(f"  ... and {len(unpaid) - 5} more")
        else:
            print("  🎉 All staff have paid!")
    
    def record_payment_interactive(self):
        """Interactive payment recording"""
        self.clear_screen()
        self.show_header()
        print("💰 RECORD NEW PAYMENT")
        print("-" * 50)
        
        try:
            emp_no = int(input("Enter Employee Number: "))
            
            # Show staff info
            staff_member = self.tracker.staff_df[self.tracker.staff_df['Emp. No.'] == emp_no]
            if staff_member.empty:
                print(f"❌ Employee number {emp_no} not found")
                return
            
            staff_info = staff_member.iloc[0]
            print(f"\n👤 Staff: {staff_info['Full Name']}")
            print(f"🏢 Department: {staff_info['Department']}")
            print(f"📊 Status: {staff_info['Status']}")
            
            if staff_info['Status'] != 'Active':
                print("❌ Cannot record payment - staff is not active")
                return
            
            # Check if already paid
            existing = self.tracker.contributions_df[
                (self.tracker.contributions_df['Emp. No.'] == emp_no) & 
                (self.tracker.contributions_df['Month of Contribution'] == self.tracker.current_month)
            ]
            
            if not existing.empty:
                print("❌ Already paid for current month")
                return
            
            # Get payment details
            print(f"\n💵 Amount: MWK 5,000 (fixed)")
            date_paid = input("Enter date (YYYY-MM-DD) or press Enter for today: ")
            received_by = input("Enter recipient or press Enter for 'Treasurer': ")
            notes = input("Enter notes (optional): ")
            
            if not date_paid:
                date_paid = datetime.now().strftime('%Y-%m-%d')
            if not received_by:
                received_by = "Treasurer"
            
            success, message = self.tracker.record_payment(emp_no, 5000, date_paid, received_by, notes)
            print(f"\n{message}")
            
        except ValueError:
            print("❌ Error: Please enter a valid employee number")
        except Exception as e:
            print(f"❌ Error: {e}")
    
    def show_unpaid_list(self):
        """Show complete unpaid list"""
        self.clear_screen()
        self.show_header()
        
        unpaid = self.tracker.get_unpaid_list()
        print("📋 COMPLETE UNPAID STAFF LIST")
        print("-" * 50)
        print(f"Total unpaid: {len(unpaid)} staff members\n")
        
        if len(unpaid) > 0:
            for _, staff in unpaid.iterrows():
                print(f"  {staff['Emp. No.']:4} | {staff['Full Name']:30} | {staff['Department']}")
        else:
            print("  🎉 All staff have paid for the current month!")
    
    def show_staff_directory(self):
        """Show staff directory"""
        self.clear_screen()
        self.show_header()
        
        print("👥 STAFF DIRECTORY")
        print("-" * 50)
        
        for dept in self.tracker.staff_df['Department'].unique():
            dept_staff = self.tracker.staff_df[self.tracker.staff_df['Department'] == dept]
            print(f"\n🏢 {dept} ({len(dept_staff)} staff):")
            for _, staff in dept_staff.iterrows():
                status_icon = "✅" if staff['Status'] == 'Active' else "⏸️" if staff['Status'] == 'On Suspension' else "🚗"
                print(f"  {staff['Emp. No.']:4} | {staff['Full Name']:30} | {status_icon} {staff['Status']}")
    
    def export_data_menu(self):
        """Export data menu"""
        self.clear_screen()
        self.show_header()
        
        print("💾 EXPORT DATA")
        print("-" * 50)
        
        success, message = self.tracker.export_all_data()
        print(message)
        
        if success:
            print("\n📁 Files in current directory:")
            files = [f for f in os.listdir('.') if f.endswith(('.csv', '.xlsx'))]
            for file in files:
                print(f"  📄 {file}")
    
    def show_menu(self):
        """Show main menu"""
        print("\n" + "=" * 50)
        print("📋 MAIN MENU")
        print("=" * 50)
        print("1. 📊 View Dashboard")
        print("2. 💰 Record Payment") 
        print("3. 📋 View Unpaid List")
        print("4. 👥 Staff Directory")
        print("5. 💾 Export Data")
        print("6. 🚪 Exit")
        print("-" * 50)
    
    def run(self):
        """Main program loop"""
        print("🚀 Starting Staff Return Lilongwe Tracker...")
        
        # Add some sample data if no payments exist
        if len(self.tracker.contributions_df) == 0:
            print("📝 Adding sample payments for demonstration...")
            sample_payments = [(821, "2025-11-05"), (65, "2025-11-05")]
            for emp_no, date in sample_payments:
                self.tracker.record_payment(emp_no, date_paid=date)
        
        while True:
            self.clear_screen()
            self.show_header()
            self.show_dashboard()
            self.show_menu()
            
            choice = input("\nEnter your choice (1-6): ").strip()
            
            if choice == '1':
                self.show_dashboard()
            elif choice == '2':
                self.record_payment_interactive()
            elif choice == '3':
                self.show_unpaid_list()
            elif choice == '4':
                self.show_staff_directory()
            elif choice == '5':
                self.export_data_menu()
            elif choice == '6':
                print("\n👋 Thank you for using Staff Return Lilongwe Tracker!")
                print("💾 All data has been automatically saved.")
                break
            else:
                print("❌ Invalid choice. Please enter 1-6.")
            
            if choice != '6':
                input("\nPress Enter to continue...")

def main():
    """Main function"""
    try:
        # Check if required packages are installed
        import pandas as pd
        import numpy as np
    except ImportError as e:
        print("❌ Missing required packages. Please install:")
        print("   pip install pandas numpy openpyxl")
        return
    
    print("🏢 Staff Return Lilongwe - Standalone Tracker")
    print("Loading system...")
    
    # Initialize tracker and interface
    tracker = StaffReturnTracker()
    interface = TrackerInterface(tracker)
    
    # Run the interface
    interface.run()

if __name__ == "__main__":
    main()
    