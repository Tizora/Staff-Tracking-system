import streamlit as st
import pandas as pd
from staff_return_tracker import StaffReturnTracker


def main():
    st.set_page_config(page_title="Staff Return Dashboard", layout="wide")
    tracker = StaffReturnTracker()

    stats = tracker.get_summary_stats()
    dept_df = tracker.get_department_stats()
    unpaid_df = tracker.get_unpaid_list()
    recent = tracker.get_recent_payments()

    st.title("Staff Return — Dashboard")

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
            chart_df = pd.DataFrame({
                'Paid': dept_df['Paid'].astype(int).values,
                'Rate': dept_df['Rate'].astype(float).values
            }, index=dept_df['Department'].astype(str).values)

            st.bar_chart(chart_df['Paid'])
            st.line_chart(chart_df['Rate'])
        else:
            st.info("No department data available yet")

    st.markdown("---")
    st.caption("Developed by Tizora — Streamlit view of the Staff Return system")


if __name__ == '__main__':
    main()
