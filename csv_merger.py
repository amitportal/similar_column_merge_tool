import pandas as pd
import json
from typing import List, Tuple, Dict, Optional
import logging
from csv_matcher import CSVIngestor

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSVMerger:
    """
    Handles merging of two CSV files based on matched columns and exports results
    """
    
    def __init__(self):
        self.matches = []
        self.merged_df = None
    
    def merge_csv_files(self, 
                        df1: pd.DataFrame, 
                        df2: pd.DataFrame, 
                        matches: List[Tuple[str, str, float]],
                        join_type: str = 'outer',
                        include_unmatched: bool = False,
                        include_matched_only: bool = False,
                        file1_name: str = "file1",
                        file2_name: str = "file2") -> pd.DataFrame:
        """
        Concatenate two DataFrames with proper column mapping
        
        Args:
            df1: First DataFrame (reference file)
            df2: Second DataFrame
            matches: List of tuples (col1, col2, similarity_score) representing matches
            join_type: Type of join ('outer', 'inner', 'left', 'right')
            include_unmatched: Whether to include unmatched columns in the result
            include_matched_only: Whether to include only matched columns (True) or all from file1 (False)
            file1_name: Name of the first file (for proper suffixes)
            file2_name: Name of the second file (for proper suffixes)
            
        Returns:
            Merged DataFrame with rows from both df1 + df2 with proper column mapping
        """
        # Create the unified column structure based on matches
        matched_cols_mapping = {col1: col2 for col1, col2, _ in matches}
        matched_df2_cols = {col2 for _, col2, _ in matches}
        unmatched_df1_cols = [col for col in df1.columns if col not in matched_cols_mapping.keys()]
        unmatched_df2_cols = [col for col in df2.columns if col not in matched_df2_cols]
        
        # For the full columns case (include_matched_only=False, include_unmatched=True), 
        # create columns in the specific order: mapped + unmapped_file1 + unmapped_file2
        if include_matched_only == False and include_unmatched == True:
            # Get base file names for suffixes
            file1_base = file1_name.split('.')[0] if '.' in file1_name else file1_name
            file2_base = file2_name.split('.')[0] if '.' in file2_name else file2_name
            
            # Create the merged dataframe with proper column order
            merged_df_dict = {}
            
            # 1. Add all matched columns (with names from file 1)
            for col1, col2 in matched_cols_mapping.items():
                # Use data from df1 for the first part, df2 for the second part
                df1_values = df1[col1].tolist()
                df2_values = df2[col2].tolist()
                
                # Concatenate the values
                all_values = df1_values + df2_values
                merged_df_dict[col1] = all_values
            
            # 2. Add all unmatched columns from file 1 (with suffix _file1_name)
            for col1 in unmatched_df1_cols:
                # Only df1 has values, df2 positions will be NaN
                df1_values = df1[col1].tolist()
                # Add NaN values for df2's rows
                df2_nan_values = [pd.NA] * len(df2)
                all_values = df1_values + df2_nan_values
                new_col_name = f"{col1}_{file1_base}"
                merged_df_dict[new_col_name] = all_values
            
            # 3. Add all unmatched columns from file 2 (with suffix _file2_name)
            for col2 in unmatched_df2_cols:
                # df1 positions will be NaN, df2 has actual values
                df1_nan_values = [pd.NA] * len(df1)
                df2_values = df2[col2].tolist()
                all_values = df1_nan_values + df2_values
                new_col_name = f"{col2}_{file2_base}"
                merged_df_dict[new_col_name] = all_values
            
            # Create the merged dataframe
            merged_df = pd.DataFrame(merged_df_dict)
            
        else:
            # For other cases, use the original logic
            # Create a new dataframe with the proper structure
            merged_df_dict = {}
            
            # Process matched columns (always included)
            for col1, col2 in matched_cols_mapping.items():
                # Use data from df1 for the first part, df2 for the second part
                df1_values = df1[col1].tolist()
                df2_values = df2[col2].tolist()
                
                # Concatenate the values
                all_values = df1_values + df2_values
                merged_df_dict[col1] = all_values
            
            # If not matched only mode, include all unmatched columns from file 1
            if not include_matched_only:
                for col1 in unmatched_df1_cols:
                    # Only df1 has values, df2 positions will be NaN
                    df1_values = df1[col1].tolist()
                    # Add NaN values for df2's rows
                    df2_nan_values = [pd.NA] * len(df2)
                    all_values = df1_values + df2_nan_values
                    merged_df_dict[col1] = all_values
            
            # Process unmatched columns from df2 if include_unmatched is True
            if include_unmatched:
                # Get base names for file suffixes
                file1_base = file1_name.split('.')[0] if '.' in file1_name else file1_name
                file2_base = file2_name.split('.')[0] if '.' in file2_name else file2_name
                
                if include_matched_only:
                    # Add unmatched from file 1 with proper suffix
                    for col in unmatched_df1_cols:
                        new_col_name = f"{col}_{file1_base}_unmapped"
                        while new_col_name in merged_df_dict:
                            new_col_name = f"{new_col_name}_duplicate"
                        # Only df1 has values, df2 positions will be NaN
                        df1_values = df1[col].tolist()
                        df2_nan_values = [pd.NA] * len(df2)
                        all_values = df1_values + df2_nan_values
                        merged_df_dict[new_col_name] = all_values
                    
                    # Add unmatched from file 2 with proper suffix
                    for col2 in unmatched_df2_cols:
                        # df1 positions will be NaN, df2 has actual values
                        df1_nan_values = [pd.NA] * len(df1)
                        df2_values = df2[col2].tolist()
                        all_values = df1_nan_values + df2_values
                        new_col_name = f"{col2}_{file2_base}_unmapped"
                        while new_col_name in merged_df_dict:
                            new_col_name = f"{new_col_name}_duplicate"
                        merged_df_dict[new_col_name] = all_values
                else:
                    # Use simple naming as before for unmatched file2 columns when not in matched-only mode
                    for col2 in unmatched_df2_cols:
                        # df1 positions will be NaN, df2 has actual values
                        df1_nan_values = [pd.NA] * len(df1)
                        df2_values = df2[col2].tolist()
                        all_values = df1_nan_values + df2_values
                        # Use appropriate naming
                        new_col_name = f"{col2}_from_file2"
                        while new_col_name in merged_df_dict:
                            new_col_name = f"{new_col_name}_duplicate"
                        merged_df_dict[new_col_name] = all_values
            
            # Create the merged dataframe
            merged_df = pd.DataFrame(merged_df_dict)
        
        self.merged_df = merged_df
        self.matches = matches
        
        return merged_df
    
    def create_schema(self, 
                      df1_columns: List[str], 
                      df2_columns: List[str], 
                      matches: List[Tuple[str, str, float]], 
                      file1_name: str = "file1", 
                      file2_name: str = "file2") -> Dict:
        """
        Create a schema describing the unified columns and their sources
        
        Args:
            df1_columns: List of column names from first DataFrame
            df2_columns: List of column names from second DataFrame
            matches: List of tuples (col1, col2, similarity_score) representing matches
            file1_name: Name of the first file
            file2_name: Name of the second file
            
        Returns:
            Schema dictionary describing unified columns and their sources
        """
        schema = {
            "unified_columns": [],
            "column_mappings": {},
            "unmatched_columns": {
                f"{file1_name}_unmatched": [],
                f"{file2_name}_unmatched": []
            },
            "match_confidence_scores": [],
            "source_files": {
                "file1": file1_name,
                "file2": file2_name
            }
        }
        
        # Convert matches to sets for easier lookup
        matched_df1_cols = set()
        matched_df2_cols = set()
        
        for col1, col2, score in matches:
            matched_df1_cols.add(col1)
            matched_df2_cols.add(col2)
            schema["column_mappings"][col1] = {
                "mapped_to": col2,
                "source_file": file2_name,
                "confidence_score": score
            }
            schema["column_mappings"][col2] = {
                "mapped_to": col1,
                "source_file": file1_name, 
                "confidence_score": score
            }
            schema["match_confidence_scores"].append({
                f"{file1_name}_column": col1,
                f"{file2_name}_column": col2,
                "confidence_score": score
            })
        
        # Add unified columns
        all_unified_cols = set()
        
        # Add matched columns (using the first column name as the unified name)
        for col1, col2, score in matches:
            unified_name = f"{col1}"  # Using col1 as unified name
            schema["unified_columns"].append({
                "unified_name": unified_name,
                "original_columns": [col1, col2],
                "source_files": [file1_name, file2_name],
                "confidence_score": score
            })
            all_unified_cols.add(unified_name)
        
        # Add unmatched columns from file 1
        for col in df1_columns:
            if col not in matched_df1_cols:
                schema["unified_columns"].append({
                    "unified_name": col,
                    "original_columns": [col],
                    "source_files": [file1_name],
                    "confidence_score": 0.0
                })
                all_unified_cols.add(col)
                schema["unmatched_columns"][f"{file1_name}_unmatched"].append(col)
        
        # Add unmatched columns from file 2
        for col in df2_columns:
            if col not in matched_df2_cols:
                schema["unified_columns"].append({
                    "unified_name": f"{col}_from_{file2_name}",
                    "original_columns": [col],
                    "source_files": [file2_name],
                    "confidence_score": 0.0
                })
                all_unified_cols.add(f"{col}_from_{file2_name}")
                schema["unmatched_columns"][f"{file2_name}_unmatched"].append(col)
        
        # Sort results for readability
        schema["unified_columns"].sort(key=lambda x: x["unified_name"])
        schema["unmatched_columns"][f"{file1_name}_unmatched"].sort()
        schema["unmatched_columns"][f"{file2_name}_unmatched"].sort()
        schema["match_confidence_scores"].sort(key=lambda x: x["confidence_score"], reverse=True)
        
        return schema
    
    def export_results(self, 
                       merged_df: pd.DataFrame, 
                       schema: Dict, 
                       output_csv_path: str = "merged.csv", 
                       output_schema_path: str = "schema.json") -> Tuple[str, str]:
        """
        Export merged DataFrame and schema to files
        
        Args:
            merged_df: The merged DataFrame to export
            schema: The schema dictionary to export
            output_csv_path: Path for the merged CSV file
            output_schema_path: Path for the schema JSON file
            
        Returns:
            Tuple of (csv_path, schema_path) for the exported files
        """
        # Export merged CSV
        merged_df.to_csv(output_csv_path, index=False)
        logger.info(f"Exported merged data to {output_csv_path}")
        
        # Export schema JSON
        with open(output_schema_path, 'w') as f:
            json.dump(schema, f, indent=2, default=str)  # default=str handles datetime serialization
        logger.info(f"Exported schema to {output_schema_path}")
        
        return output_csv_path, output_schema_path


def test_merge_functionality():
    """
    Test the merge and export functionality
    """
    # Load test data
    df1 = pd.read_csv("federal_test.csv")
    df2 = pd.read_csv("commercial_engagements.csv")
    
    print("DF1 columns:", df1.columns.tolist())
    print("DF2 columns:", df2.columns.tolist())
    
    # Define some sample matches (in a real scenario, these would come from the embedding matcher)
    sample_matches = [
        ("Project_ID", "Engagement_ID", 0.95),
        ("Cost_Center", "Org_Code", 0.89),
        ("Expense_Total", "Actual_Spend", 0.92),
        ("Start_Date", "Launch_Date", 0.85),
        ("Project_Manager", "Account_Manager", 0.78)
    ]
    
    # Initialize merger
    merger = CSVMerger()
    
    # Perform merge
    merged_df = merger.merge_csv_files(df1, df2, sample_matches)
    
    print(f"\nMerged DataFrame shape: {merged_df.shape}")
    print("Merged columns:", merged_df.columns.tolist())
    print("\nFirst few rows of merged data:")
    print(merged_df.head())
    
    # Create schema
    schema = merger.create_schema(df1.columns.tolist(), df2.columns.tolist(), sample_matches)
    
    print(f"\nSchema contains {len(schema['unified_columns'])} unified columns")
    print(f"Found {len(schema['match_confidence_scores'])} matches")
    print(f"{len(schema['unmatched_columns']['file1_unmatched'])} unmatched columns in file 1")
    print(f"{len(schema['unmatched_columns']['file2_unmatched'])} unmatched columns in file 2")
    
    # Export results
    csv_path, schema_path = merger.export_results(merged_df, schema)
    
    print(f"\nExported merged CSV to: {csv_path}")
    print(f"Exported schema JSON to: {schema_path}")
    
    # Verify exports
    exported_df = pd.read_csv(csv_path)
    print(f"Verification - Re-read merged CSV shape: {exported_df.shape}")
    
    with open(schema_path, 'r') as f:
        exported_schema = json.load(f)
    print(f"Verification - Re-read schema with {len(exported_schema['unified_columns'])} unified columns")


if __name__ == "__main__":
    test_merge_functionality()