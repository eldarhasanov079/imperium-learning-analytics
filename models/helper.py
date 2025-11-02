import pandas as pd

# data
df = pd.read_csv("./la_dataset_lms_item_dim.csv",  dtype={"LMS_ITEM_ID": str, "MODULE_INSTANCE_ID": str})
avg_interactions = pd.read_csv("./avg_interactions_per_lms.csv", dtype={"LMS_ITEM_ID": str})

def fetch_all_lms_on_module_items(module_id: str, df: pd.DataFrame):
    """
    Return all LMS_ITEM_ID values associated with a given module_instance_id.
    """
    # Make sure columns are strings
    for c in ("LMS_ITEM_ID", "MODULE_INSTANCE_ID"):
        if c in df.columns:
            df[c] = df[c].astype(str)

    # Filter and return as a list
    module_items = df.loc[df["MODULE_INSTANCE_ID"] == module_id, "LMS_ITEM_ID"].tolist()

    return module_items

def get_avg_interaction_on_lms(lms_item_id: str, avg_df: pd.DataFrame):
    """
    Given an LMS_ITEM_ID, return its average interaction count.
    """
    # Make sure it's a string to match dtype
    lms_item_id = str(lms_item_id)
    avg_df["LMS_ITEM_ID"] = avg_df["LMS_ITEM_ID"].astype(str)

    row = avg_df.loc[avg_df["LMS_ITEM_ID"] == lms_item_id]
    if row.empty:
        return 0
    else:
        return float(row["AVG_INTERACTION_COUNT"].iloc[0])


# --- Example usage ---
module_id = "I2301680"  # change this to the module you're inspecting
module_items = fetch_all_lms_on_module_items(module_id, df)

print(f"Found {len(module_items)} items for module {module_id}:")
print(module_items)

lms_id = "1667228915"
avg = get_avg_interaction_on_lms(lms_id, avg_interactions)

print(f"Average interactions for LMS item {lms_id}: {avg:.2f}")

