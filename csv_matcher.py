import pandas as pd
import numpy as np
from typing import List, Tuple, Dict, Optional
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class CSVIngestor:
    """
    Handles CSV file ingestion and parsing
    """
    
    def __init__(self):
        self.file1_data = None
        self.file2_data = None
        self.file1_columns = []
        self.file2_columns = []
        
    def load_csv(self, file_path: str, is_file1: bool = True) -> pd.DataFrame:
        """
        Load a CSV file and store its information
        
        Args:
            file_path: Path to the CSV file
            is_file1: Whether this is the first file (True) or second file (False)
            
        Returns:
            DataFrame containing the CSV data
        """
        try:
            # Read CSV with pandas
            df = pd.read_csv(file_path)
            
            # Store the data
            if is_file1:
                self.file1_data = df
                self.file1_columns = df.columns.tolist()
                logger.info(f"Loaded file 1: {file_path} with {len(self.file1_columns)} columns")
            else:
                self.file2_data = df
                self.file2_columns = df.columns.tolist()
                logger.info(f"Loaded file 2: {file_path} with {len(self.file2_columns)} columns")
                
            return df
            
        except Exception as e:
            logger.error(f"Error loading CSV file {file_path}: {str(e)}")
            raise
    
    def load_dataframes(self, df1: pd.DataFrame, df2: pd.DataFrame):
        """
        Load data directly from DataFrames instead of file paths
        """
        self.file1_data = df1
        self.file2_data = df2
        self.file1_columns = df1.columns.tolist()
        self.file2_columns = df2.columns.tolist()
        
        logger.info(f"Loaded file 1 with {len(self.file1_columns)} columns")
        logger.info(f"Loaded file 2 with {len(self.file2_columns)} columns")
    
    def get_column_samples(self, df: pd.DataFrame, column: str, sample_size: int = 5) -> List[str]:
        """
        Get sample values from a column for embedding comparison
        
        Args:
            df: DataFrame containing the column
            column: Name of the column
            sample_size: Number of sample rows to take
            
        Returns:
            List of string representations of sample values
        """
        try:
            # Get non-null values for the column
            col_data = df[column].dropna()
            
            # Take a sample of values and convert to string
            if len(col_data) > sample_size:
                sample_data = col_data.head(sample_size)
            else:
                sample_data = col_data
                
            # Convert to string for embedding processing
            samples = [str(val) for val in sample_data.values]
            
            return samples
            
        except Exception as e:
            logger.error(f"Error getting samples from column {column}: {str(e)}")
            return [""]
    
    def get_column_info(self, is_file1: bool = True) -> Dict[str, List[str]]:
        """
        Get column names and sample values for either file
        
        Args:
            is_file1: Whether to get info for file 1 (True) or file 2 (False)
            
        Returns:
            Dictionary mapping column names to sample values
        """
        if is_file1 and self.file1_data is not None:
            df = self.file1_data
            columns = self.file1_columns
        elif not is_file1 and self.file2_data is not None:
            df = self.file2_data
            columns = self.file2_columns
        else:
            raise ValueError("Data not loaded for specified file")
            
        column_info = {}
        for col in columns:
            column_info[col] = self.get_column_samples(df, col)
            
        return column_info
    
    def get_column_names(self, is_file1: bool = True) -> List[str]:
        """
        Get column names for either file
        
        Args:
            is_file1: Whether to get names for file 1 (True) or file 2 (False)
            
        Returns:
            List of column names
        """
        if is_file1:
            return self.file1_columns
        else:
            return self.file2_columns


def test_csv_ingestion():
    """
    Test function for CSV ingestion
    """
    # Create synthetic test data
    import io
    import csv
    
    # Test data for file 1
    file1_data = """Project_ID,Client_Code,Cost_Center,Expense_Total
1,A001,CC101,15000
2,A002,CC102,25000
3,A003,CC103,30000"""
    
    file2_data = """Engagement_ID,Org_Code,Actual_Spend
101,CC101,14800
102,CC102,25200
103,CC103,29500"""
    
    # Write test data to files
    with open("test_file1.csv", "w") as f:
        f.write(file1_data)
    
    with open("test_file2.csv", "w") as f:
        f.write(file2_data)
    
    # Test ingestion
    ingestor = CSVIngestor()
    
    df1 = ingestor.load_csv("test_file1.csv", is_file1=True)
    df2 = ingestor.load_csv("test_file2.csv", is_file1=False)
    
    print("File 1 columns:", ingestor.get_column_names(is_file1=True))
    print("File 2 columns:", ingestor.get_column_names(is_file1=False))
    
    print("\nFile 1 column info:")
    for col, samples in ingestor.get_column_info(is_file1=True).items():
        print(f"  {col}: {samples[:3]}")  # Show first 3 samples
    
    print("\nFile 2 column info:")
    for col, samples in ingestor.get_column_info(is_file1=False).items():
        print(f"  {col}: {samples[:3]}")  # Show first 3 samples
    
    # Clean up
    import os
    os.remove("test_file1.csv")
    os.remove("test_file2.csv")


if __name__ == "__main__":
    test_csv_ingestion()