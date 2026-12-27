"""Shared Streamlit sidebar filter state across multipage navigation."""

import pandas as pd
import streamlit as st


FILTER_NAMES = ("years", "months", "accounts", "include_categories", "exclude_categories")
DATE_RANGE_WIDGET_KEY = "filter_widget_date_range"
DATE_RANGE_SAVED_KEY = "saved_filter_date_range"
DATE_RANGE_DEFAULT_KEY = "default_filter_date_range"


def _save_filter(name):
    st.session_state[f"saved_filter_{name}"] = st.session_state.get(f"filter_widget_{name}", [])


def _save_date_range():
    st.session_state[DATE_RANGE_SAVED_KEY] = st.session_state.get(DATE_RANGE_WIDGET_KEY)


def persistent_multiselect(label, options, name, **kwargs):
    saved_key = f"saved_filter_{name}"
    widget_key = f"filter_widget_{name}"
    valid_options = list(options)
    if widget_key not in st.session_state:
        st.session_state[widget_key] = [
            value for value in st.session_state.get(saved_key, []) if value in valid_options
        ]
    return st.multiselect(
        label,
        valid_options,
        key=widget_key,
        on_change=_save_filter,
        args=(name,),
        **kwargs,
    )


def reset_filter_button():
    def reset():
        for name in FILTER_NAMES:
            st.session_state[f"saved_filter_{name}"] = []
            st.session_state[f"filter_widget_{name}"] = []

        default_date_range = st.session_state.get(DATE_RANGE_DEFAULT_KEY)
        if default_date_range:
            st.session_state[DATE_RANGE_SAVED_KEY] = default_date_range
            st.session_state[DATE_RANGE_WIDGET_KEY] = default_date_range

    st.sidebar.button("Reset filters", on_click=reset, use_container_width=True)


def render_date_range_filter(df, column="period"):
    """Render a persistent inclusive date range control for transaction rows."""
    if column not in df.columns:
        return None

    dates = pd.to_datetime(df[column], errors="coerce").dropna()
    if dates.empty:
        return None

    minimum = dates.min().date()
    maximum = dates.max().date()
    default_range = (minimum, maximum)
    st.session_state[DATE_RANGE_DEFAULT_KEY] = default_range

    selected_range = st.session_state.get(DATE_RANGE_SAVED_KEY, default_range)
    if not isinstance(selected_range, (tuple, list)) or len(selected_range) != 2:
        selected_range = default_range
    selected_range = tuple(
        min(max(value, minimum), maximum) for value in selected_range
    )
    if selected_range[0] > selected_range[1]:
        selected_range = default_range

    if DATE_RANGE_WIDGET_KEY not in st.session_state:
        st.session_state[DATE_RANGE_WIDGET_KEY] = selected_range

    st.sidebar.date_input(
        "Date range",
        min_value=minimum,
        max_value=maximum,
        key=DATE_RANGE_WIDGET_KEY,
        on_change=_save_date_range,
        help="Choose an inclusive start and end date. Existing filters still apply.",
    )
    selected_range = st.session_state[DATE_RANGE_WIDGET_KEY]
    if not isinstance(selected_range, (tuple, list)):
        selected_range = (selected_range, selected_range)
    elif len(selected_range) == 1:
        selected_range = (selected_range[0], selected_range[0])
    elif len(selected_range) != 2:
        selected_range = default_range

    selected_range = tuple(selected_range)
    st.session_state[DATE_RANGE_SAVED_KEY] = selected_range
    return None if selected_range == default_range else selected_range


def apply_date_range(df, date_range, column="period"):
    if date_range is None or column not in df.columns:
        return df

    dates = pd.to_datetime(df[column], errors="coerce").dt.date
    return df[dates.between(date_range[0], date_range[1])]
