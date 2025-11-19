import streamlit as st
import pandas as pd
import plotly.express as px
from staff_return_tracker import StaffReturnTracker


def main():
    st.set_page_config(page_title="Staff Return Dashboard", layout="wide")
    tracker = StaffReturnTracker()

    stats = tracker.get_summary_stats()
    dept_df = tracker.get_department_stats()
    unpaid_df = tracker.get_unpaid_list()
    recent = tracker.get_recent_payments()

    st.title("Staff Return — Dashboard")

    # Sidebar: upload and search
    st.sidebar.header("Actions")
    uploaded = st.sidebar.file_uploader("Upload staff CSV/XLSX", type=["csv", "xlsx"])
    search_q = st.sidebar.text_input("Search staff (name or Emp. No.)")

    # handle upload
    if uploaded is not None:
        try:
            if uploaded.name.endswith('.csv'):
                new_df = pd.read_csv(uploaded)
            else:
                new_df = pd.read_excel(uploaded)

            st.sidebar.write("Preview of uploaded file:")
            st.sidebar.dataframe(new_df.head())

            mode = st.sidebar.radio("Import mode", ("Append", "Replace"))
            if st.sidebar.button("Import now"):
                if mode == 'Replace':
                    tracker.staff_df = new_df
                    tracker.save_staff_data()
                    st.success("Replaced staff_master_list.csv with uploaded data")
                else:
                    # append by Emp. No. (avoid duplicates)
                    existing = tracker.staff_df
                    merged = pd.concat([existing, new_df], ignore_index=True)
                    merged = merged.drop_duplicates(subset=['Emp. No.'], keep='last')
                    tracker.staff_df = merged
                    tracker.save_staff_data()
                    st.success("Appended uploaded staff (deduped by Emp. No.)")

    c1, c2, c3 = st.columns(3)
    c1.metric("Active Staff", stats.get('Total Active Staff', 0))
    c2.metric("Paid", stats.get('Paid Staff', 0))
    c3.metric("Collection Rate", f"{stats.get('Collection Rate', 0):.1f}%")

    st.markdown("---")

    left, right = st.columns((2,3))

    with left:
        st.subheader("Unpaid Staff (Top 10)")
        st.table(unpaid_df.head(10))

        st.subheader("Recent Payments")
        st.table(recent.head(10))

    with right:
        st.subheader("Department Performance")
        if not dept_df.empty:
            fig = px.bar(dept_df, x='Department', y='Paid', title='Paid by Department', labels={'Paid':'Paid Count'})
            st.plotly_chart(fig, use_container_width=True)
            fig2 = px.line(dept_df, x='Department', y='Rate', markers=True, title='Collection Rate by Department')
            st.plotly_chart(fig2, use_container_width=True)
        else:
            st.info("No department data available yet")

    st.markdown("---")
    st.caption("Developed by Tizora — Streamlit view of the Staff Return system")

    # Search and edit
    st.markdown("## Staff Directory & Search")
    staff_df = tracker.staff_df.copy()
    if search_q:
        q = str(search_q).strip().lower()
        mask = staff_df['Full Name'].str.lower().str.contains(q, na=False) | staff_df['Emp. No.'].astype(str).str.contains(q)
        filtered = staff_df[mask]
    else:
        filtered = staff_df

    st.dataframe(filtered.reset_index(drop=True))

    st.markdown("### Edit a staff record")
    emp_options = filtered['Emp. No.'].astype(str).tolist()
    if emp_options:
        chosen = st.selectbox("Select Emp. No.", emp_options)
        emp_no = int(chosen)
        row = tracker.staff_df[tracker.staff_df['Emp. No.'] == emp_no].iloc[0]

        with st.form(key=f"edit_{emp_no}"):
            full_name = st.text_input("Full Name", value=row.get('Full Name', ''))
            department = st.text_input("Department", value=row.get('Department', ''))
            status = st.selectbox("Status", options=["Active", "On Suspension", "Left"], index=0 if row.get('Status','')=='Active' else 1)
            monthly = st.number_input("Monthly Obligation (MWK)", value=int(row.get('Monthly Obligation (MWK)', 5000)))
            submitted = st.form_submit_button("Save")
            if submitted:
                ok, msg = tracker.update_staff(emp_no, **{
                    'Full Name': full_name,
                    'Department': department,
                    'Status': status,
                    'Monthly Obligation (MWK)': monthly
                })
                if ok:
                    st.success(msg)
                else:
                    st.error(msg)



if __name__ == '__main__':
    main()
