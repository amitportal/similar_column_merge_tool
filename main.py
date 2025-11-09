import streamlit as st
import pandas as pd
import numpy as np
from csv_matcher import CSVIngestor
from embeddings_matcher import EmbeddingsMatcher
from csv_merger import CSVMerger
import json
import os
from typing import List, Tuple, Dict
import tempfile
import logging

# Configure logging to respect Streamlit config
logger = logging.getLogger(__name__)
logger.setLevel(logging.DEBUG)

# Create console handler
console_handler = logging.StreamHandler()
console_handler.setLevel(logging.DEBUG)

# Create formatter using the Streamlit config format
formatter = logging.Formatter('%(asctime)s %(message)s')
console_handler.setFormatter(formatter)

# Add handler to logger if not already added
if not logger.handlers:
    logger.addHandler(console_handler)
    logger.propagate = False

def main():
    # Set wide layout for better visibility
    st.set_page_config(
        page_title="🤖 AI CSV Column Matching Tool",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    st.title("🤖 AI CSV Column Matching Tool")
    st.markdown("""
    This tool uses AI embeddings to detect matching columns between two CSV files and generates a merged output.
    Simply upload two CSV files and the tool will find semantically similar columns automatically.
    You can also manually match unmatched columns using the visual interface.
    """)
    
    # Initialize session state
    if 'matches' not in st.session_state:
        st.session_state.matches = []
        logger.info("Initialized matches in session state")
    if 'manual_matches' not in st.session_state:
        st.session_state.manual_matches = {}
        logger.info("Initialized manual_matches in session state")
    if 'merged_df' not in st.session_state:
        st.session_state.merged_df = None
    if 'schema' not in st.session_state:
        st.session_state.schema = None
    if 'df1' not in st.session_state:
        st.session_state.df1 = None
        logger.info("Initialized df1 in session state")
    if 'df2' not in st.session_state:
        st.session_state.df2 = None
        logger.info("Initialized df2 in session state")
    if 'all_matches' not in st.session_state:
        st.session_state.all_matches = []
        logger.info("Initialized all_matches in session state")
    if 'similarity_cache' not in st.session_state:
        st.session_state.similarity_cache = {}
        logger.info("Initialized similarity_cache in session state")
    if 'matched_pairs' not in st.session_state:
        st.session_state.matched_pairs = []
        logger.info("Initialized matched_pairs in session state")
    
    # File uploaders
    col1, col2 = st.columns(2)
    
    with col1:
        uploaded_file1 = st.file_uploader("Upload First CSV File", type=["csv"], key="file1")
    
    with col2:
        uploaded_file2 = st.file_uploader("Upload Second CSV File", type=["csv"], key="file2")
    
    # Process files when both are uploaded
    if uploaded_file1 is not None and uploaded_file2 is not None:
        # Create CSVIngestor instance
        ingestor = CSVIngestor()
        
        try:
            # Load both CSV files
            df1 = pd.read_csv(uploaded_file1)
            df2 = pd.read_csv(uploaded_file2)
            
            # Load data into ingestor
            ingestor.load_dataframes(df1, df2)
            
            # Store dataframes in session state
            st.session_state.df1 = df1
            st.session_state.df2 = df2
            
            # Show file information
            st.subheader("📁 Uploaded Files Information")
            col_info1, col_info2 = st.columns(2)
            
            with col_info1:
                st.write(f"**File 1:** {uploaded_file1.name}")
                st.write(f"- Shape: {df1.shape}")
                st.write(f"- Columns: {', '.join(df1.columns)}")
            
            with col_info2:
                st.write(f"**File 2:** {uploaded_file2.name}")
                st.write(f"- Shape: {df2.shape}")
                st.write(f"- Columns: {', '.join(df2.columns)}")
            
            # Show sample data
            st.subheader("📊 Sample Data")
            sample_cols = st.columns(2)
            
            with sample_cols[0]:
                st.write("**File 1 Sample:**")
                st.dataframe(df1.head())
            
            with sample_cols[1]:
                st.write("**File 2 Sample:**")
                st.dataframe(df2.head())
            
            # Matching parameters
            st.subheader("⚙️ AI Matching Parameters")
            col_params1, col_params2 = st.columns(2)
            
            with col_params1:
                similarity_threshold = st.slider(
                    "Similarity Threshold", 
                    min_value=0.0, 
                    max_value=1.0, 
                    value=0.5, 
                    step=0.05,
                    help="Minimum similarity score for a column match to be considered valid"
                )
            
            # Perform AI matching when button is clicked
            if st.button("🔍 Find AI Column Matches", type="primary"):
                with st.spinner("Processing files and finding AI matches..."):
                    try:
                        # Get column info with samples
                        file1_info = ingestor.get_column_info(is_file1=True)
                        file2_info = ingestor.get_column_info(is_file1=False)
                        
                        # Perform matching using embeddings
                        matcher = EmbeddingsMatcher()
                        matches = matcher.match_columns(
                            file1_info, 
                            file2_info, 
                            threshold=similarity_threshold
                        )
                        
                        st.session_state.matches = matches
                        st.session_state.all_matches = matches.copy()
                        
                        if matches:
                            st.success(f"✅ Found {len(matches)} AI column matches!")
                            
                            # Display matches
                            st.subheader("📋 AI-Found Column Matches")
                            
                            for i, (col1, col2, score) in enumerate(matches):
                                col_match = st.columns([3, 1, 3, 1])
                                with col_match[0]:
                                    st.metric(label="File 1 Column", value=col1)
                                with col_match[1]:
                                    st.write("🔄")
                                with col_match[2]:
                                    st.metric(label="File 2 Column", value=col2)
                                with col_match[3]:
                                    st.metric(label="Score", value=f"{score:.3f}")
                        else:
                            st.warning("⚠️ No AI matches found above the threshold. You can manually match columns below.")
                    
                    except Exception as e:
                        st.error(f"❌ Error during AI matching: {str(e)}")
                        st.exception(e)
        
            # Show unmatched columns and manual matching interface
            if st.session_state.df1 is not None and st.session_state.df2 is not None:
                st.subheader("🖱️ Manual Column Matching")
                
                # Calculate all possible similarities between unmatched columns if not already done
                if 'similarity_cache' not in st.session_state:
                    st.session_state.similarity_cache = {}
                
                # Determine unmatched columns - CONSISTENTLY use all matches (AI + manual)
                all_matched_cols1 = set([match[0] for match in st.session_state.all_matches])  # Include both AI and manual matches
                all_matched_cols2 = set([match[1] for match in st.session_state.all_matches])  # Include both AI and manual matches
                
                unmatched_cols1 = [col for col in st.session_state.df1.columns if col not in all_matched_cols1]
                unmatched_cols2 = [col for col in st.session_state.df2.columns if col not in all_matched_cols2]
                
                logger.debug(f"Unmatched columns: File1={unmatched_cols1}, File2={unmatched_cols2}")
                logger.debug(f"Total matched cols: File1={len(all_matched_cols1)}, File2={len(all_matched_cols2)}")
                logger.debug(f"Total all_matches: {len(st.session_state.all_matches)}")
                
                # Calculate similarities between unmatched columns if cache is empty or needs updating
                if unmatched_cols1 and unmatched_cols2 and not st.session_state.similarity_cache:
                    # Get sample values for all unmatched columns
                    file1_info = {col: ingestor.get_column_samples(st.session_state.df1, col) for col in unmatched_cols1}
                    file2_info = {col: ingestor.get_column_samples(st.session_state.df2, col) for col in unmatched_cols2}
                    
                    # Calculate similarities between all unmatched column pairs
                    matcher = EmbeddingsMatcher()
                    similarity_matrix, file1_names, file2_names = matcher.compute_similarity_matrix(file1_info, file2_info)
                    
                    # Store all similarities in the cache
                    for i, col1 in enumerate(file1_names):
                        for j, col2 in enumerate(file2_names):
                            st.session_state.similarity_cache[(col1, col2)] = float(similarity_matrix[i, j])
                    
                    logger.info(f"Cached similarities for {len(file1_names)}x{len(file2_names)} column pairs")
                
                st.write(f"**Unmatched in File 1:** {len(unmatched_cols1)} columns")
                st.write(f"**Unmatched in File 2:** {len(unmatched_cols2)} columns")
                
                # Show best matches for unmatched columns
                if unmatched_cols1 and unmatched_cols2:
                    st.subheader("⚖️ Best Potential Matches")
                    
                    # Create a list of (best_score, col1, best_match_col) to sort by best score
                    potential_matches = []
                    for col1 in unmatched_cols1:
                        # Find best match for this column from file 2 unmatched columns
                        best_match_score = -1
                        best_match_col = None
                        
                        for col2 in unmatched_cols2:
                            if (col1, col2) in st.session_state.similarity_cache:
                                score = st.session_state.similarity_cache[(col1, col2)]
                                if score > best_match_score:
                                    best_match_score = score
                                    best_match_col = col2
                        
                        if best_match_col:
                            potential_matches.append((best_match_score, col1, best_match_col))
                    
                    # Sort by best match score in descending order
                    potential_matches.sort(key=lambda x: x[0], reverse=True)
                    
                    # Display the sorted matches
                    for idx, (best_match_score, col1, best_match_col) in enumerate(potential_matches):
                        col_disp = st.columns([0.5, 3, 1, 3, 1])
                        with col_disp[0]:
                            # Checkbox for individual selection
                            checkbox_key = f"select_{col1}_{best_match_col}_{idx}"
                            if checkbox_key not in st.session_state:
                                st.session_state[checkbox_key] = False
                            is_selected = st.checkbox("Select", key=checkbox_key, value=st.session_state[checkbox_key])
                        with col_disp[1]:
                            st.write(f"**{col1}**")
                            # Show sample values
                            samples1 = ingestor.get_column_samples(st.session_state.df1, col1)[:3]
                            for i, sample in enumerate(samples1):
                                st.write(f"  {sample}")
                        with col_disp[2]:
                            st.write("🔄")
                        with col_disp[3]:
                            st.write(f"**{best_match_col}**")
                            # Show sample values
                            samples2 = ingestor.get_column_samples(st.session_state.df2, best_match_col)[:3]
                            for i, sample in enumerate(samples2):
                                st.write(f"  {sample}")
                        with col_disp[4]:
                            st.metric(label="Score", value=f"{best_match_score:.3f}")
                    
                    # Apply Selected button for individual selections
                    if st.button("✅ Apply Selected Best Matches"):
                        selected_for_bulk = []
                        for idx, (best_match_score, col1, best_match_col) in enumerate(potential_matches):
                            checkbox_key = f"select_{col1}_{best_match_col}_{idx}"
                            if checkbox_key in st.session_state and st.session_state[checkbox_key]:
                                selected_for_bulk.append((col1, best_match_col, best_match_score))
                        
                        if selected_for_bulk:
                            matches_applied = 0
                            for col1, col2, score in selected_for_bulk:
                                # Check if this match already exists
                                exists = any(match[0] == col1 and match[1] == col2 for match in st.session_state.all_matches)
                                if not exists:
                                    st.session_state.manual_matches[col1] = (col2, score)
                                    logger.info(f"Added manual match: {col1} ↔ {col2}")
                                    matches_applied += 1
                                else:
                                    logger.info(f"Match already exists: {col1} ↔ {col2}")
                            
                            # Update all matches
                            st.session_state.all_matches = st.session_state.matches.copy()
                            for col1, (col2, score) in st.session_state.manual_matches.items():
                                st.session_state.all_matches.append((col1, col2, score))
                            
                            logger.info(f"Applied {matches_applied} new matches. Total matches now: {len(st.session_state.all_matches)}")
                            
                            st.success(f"✅ Applied {matches_applied} selected matches")
                            st.rerun()  # Force complete UI refresh
                        else:
                            st.warning("No matches selected")
                            logger.info("No matches selected to apply")
                    
                    # If no best matches found, indicate that
                    if not any((col1, col2) in st.session_state.similarity_cache for col1 in unmatched_cols1 for col2 in unmatched_cols2):
                        st.info("Similarity cache not populated yet. Please run AI matching first.")
                
                # Create manual matching interface (dropdowns and arrow-based)
                st.subheader("🔗 Manual Match Interface")
                
                if unmatched_cols1 and unmatched_cols2:
                    # Create manual matching interface
                    manual_col1, manual_col2 = st.columns(2)
                    
                    with manual_col1:
                        st.write("**File 1 Unmatched Columns**")
                        if unmatched_cols1:
                            logger.debug(f"File 1 unmatched columns for dropdown: {unmatched_cols1}")
                            # Sort File 1 columns by their best match scores (if we have cached similarities)
                            if st.session_state.similarity_cache:
                                # For each unmatched col in file 1, find its best match score to any unmatched col in file 2
                                col1_options_with_best_scores = []
                                for col1 in unmatched_cols1:
                                    best_score_for_col1 = -1
                                    for col2 in unmatched_cols2:
                                        if (col1, col2) in st.session_state.similarity_cache:
                                            score = st.session_state.similarity_cache[(col1, col2)]
                                            if score > best_score_for_col1:
                                                best_score_for_col1 = score
                                    
                                    # If no matches found for this col1, use 0 as default score
                                    if best_score_for_col1 == -1:
                                        best_score_for_col1 = 0
                                    
                                    col1_options_with_best_scores.append((best_score_for_col1, col1))
                                
                                # Sort by best match score in descending order
                                col1_options_with_best_scores.sort(key=lambda x: x[0], reverse=True)
                                sorted_col1_options = [item[1] for item in col1_options_with_best_scores]
                                
                                selected_col1 = st.selectbox("Select column from File 1 (sorted by best potential match):", sorted_col1_options, key="select_col1")
                            else:
                                # If no cache, just use original unmatched list
                                selected_col1 = st.selectbox("Select column from File 1:", unmatched_cols1, key="select_col1")
                        else:
                            selected_col1 = None
                            st.info("All columns in File 1 are matched")
                            logger.debug("All columns in File 1 are matched")
                    
                    with manual_col2:
                        st.write("**File 2 Unmatched Columns**")
                        if unmatched_cols2:
                            logger.debug(f"File 2 unmatched columns for dropdown: {unmatched_cols2}")
                            # Show best matches in the dropdown with score indicators
                            if selected_col1:
                                # Create a list of (score, col2, option_label) to sort by score
                                col2_options_with_scores = []
                                for col2 in unmatched_cols2:
                                    if (selected_col1, col2) in st.session_state.similarity_cache:
                                        score = st.session_state.similarity_cache[(selected_col1, col2)]
                                        option_label = f"{col2} (score: {score:.3f})"
                                    else:
                                        # Calculate similarity on the fly if not in cache
                                        try:
                                            file1_info = {selected_col1: ingestor.get_column_samples(st.session_state.df1, selected_col1)}
                                            file2_info = {col2: ingestor.get_column_samples(st.session_state.df2, col2)}
                                            matcher = EmbeddingsMatcher()
                                            similarity_matrix, _, _ = matcher.compute_similarity_matrix(file1_info, file2_info)
                                            score = float(similarity_matrix[0, 0])
                                            # Cache this value
                                            st.session_state.similarity_cache[(selected_col1, col2)] = score
                                            option_label = f"{col2} (score: {score:.3f})"
                                        except:
                                            score = 0.0
                                            option_label = col2
                                    col2_options_with_scores.append((score, col2, option_label))
                                
                                # Sort by score in descending order
                                col2_options_with_scores.sort(key=lambda x: x[0], reverse=True)
                                col2_options = [item[2] for item in col2_options_with_scores]  # Extract the option labels
                                
                                # Let user select with score indicators in the label (sorted by score)
                                selected_col2_label = st.selectbox("Select column from File 2 (with scores, sorted by similarity):", col2_options, key="select_col2")
                                # Extract actual column name from the label
                                selected_col2 = selected_col2_label.split(" (score:")[0]
                            else:
                                selected_col2 = None
                        else:
                            selected_col2 = None
                            st.info("All columns in File 2 are matched")
                            logger.debug("All columns in File 2 are matched")
                    
                    # Calculate similarity when both columns are selected
                    if selected_col1 and selected_col2:
                        # Use cached similarity score
                        similarity_score = 0.0
                        if (selected_col1, selected_col2) in st.session_state.similarity_cache:
                            similarity_score = st.session_state.similarity_cache[(selected_col1, selected_col2)]
                        
                        # Display the similarity
                        st.metric(
                            label=f"Similarity between '{selected_col1}' and '{selected_col2}':",
                            value=f"{similarity_score:.3f}",
                            delta=None
                        )
                        
                        # Show sample values for context
                        col_samples1, col_samples2 = st.columns(2)
                        with col_samples1:
                            st.write(f"**{selected_col1} samples:**")
                            samples1 = ingestor.get_column_samples(st.session_state.df1, selected_col1)[:3]  # First 3 samples
                            for i, sample in enumerate(samples1):
                                st.write(f"{i+1}. {sample}")
                        
                        with col_samples2:
                            st.write(f"**{selected_col2} samples:**")
                            samples2 = ingestor.get_column_samples(st.session_state.df2, selected_col2)[:3]  # First 3 samples
                            for i, sample in enumerate(samples2):
                                st.write(f"{i+1}. {sample}")
                    
                    # Add manual match
                    if selected_col1 and selected_col2:
                        if st.button("🔗 Add Manual Match"):
                            logger.info(f"Manual match button clicked: {selected_col1} ↔ {selected_col2}")
                            # Add the manual match with the cached similarity score
                            manual_match = (selected_col1, selected_col2, similarity_score)
                            
                            # Check if this match already exists in all_matches
                            exists = any(match[0] == selected_col1 and match[1] == selected_col2 for match in st.session_state.all_matches)
                            if not exists:
                                # Add to manual matches
                                st.session_state.manual_matches[selected_col1] = (selected_col2, similarity_score)
                                
                                # Update all matches
                                st.session_state.all_matches = st.session_state.matches.copy()
                                for col1, (col2, score) in st.session_state.manual_matches.items():
                                    st.session_state.all_matches.append((col1, col2, score))
                                
                                st.success(f"✅ Manually matched: {selected_col1} ↔ {selected_col2} (Score: {similarity_score:.3f})")
                                logger.info(f"Added manual match: {selected_col1} ↔ {selected_col2}")
                                logger.info(f"Total matches now: {len(st.session_state.all_matches)}")
                                
                                # Force a rerun to update the UI with remaining unmatched columns
                                st.rerun()
                            else:
                                st.info(f"Match {selected_col1} ↔ {selected_col2} already exists")
                                logger.info(f"Attempted duplicate match: {selected_col1} ↔ {selected_col2}")
                
                # Show all matches (AI + manual)
                if st.session_state.all_matches:
                    st.subheader("📋 All Column Matches (AI + Manual)")
                    
                    # Display all matches with ability to remove manual matches
                    all_matches_df = pd.DataFrame(st.session_state.all_matches, 
                                                  columns=["File 1 Column", "File 2 Column", "Score"])
                    st.dataframe(all_matches_df)
                    
                    # Add option to remove manual matches
                    if st.session_state.manual_matches:
                        if st.button("🗑️ Clear Manual Matches"):
                            st.session_state.manual_matches = {}
                            st.session_state.all_matches = st.session_state.matches.copy()  # Reset to AI matches only
                            st.success("Manual matches cleared")
                            st.rerun()
                
                # Merge and export when ready
                if st.session_state.all_matches:
                    if st.button("📈 Generate Merged Output (Mapped Columns Only)", type="secondary"):
                        with st.spinner("Merging files and generating schema..."):
                            try:
                                merger = CSVMerger()
                                # Only include mapped/merged columns
                                merged_df = merger.merge_csv_files(
                                    st.session_state.df1, 
                                    st.session_state.df2, 
                                    st.session_state.all_matches,
                                    include_unmatched=False,
                                    include_matched_only=True,
                                    file1_name=uploaded_file1.name,
                                    file2_name=uploaded_file2.name
                                )
                                schema = merger.create_schema(
                                    st.session_state.df1.columns.tolist(), 
                                    st.session_state.df2.columns.tolist(), 
                                    st.session_state.all_matches,
                                    file1_name=uploaded_file1.name,
                                    file2_name=uploaded_file2.name
                                )
                                
                                st.session_state.merged_df = merged_df
                                st.session_state.schema = schema
                                
                                st.success("✅ Files merged successfully!")
                                
                                # Show merged preview
                                st.subheader("📈 Merged Data Preview")
                                st.dataframe(merged_df.head(10))
                                
                                # Show schema info
                                st.subheader("📄 Schema Information")
                                col_schema1, col_schema2 = st.columns(2)
                                
                                with col_schema1:
                                    st.write(f"**Unified Columns:** {len(schema['unified_columns'])}")
                                    st.write(f"**Total Matches:** {len(schema['match_confidence_scores'])}")
                                
                                with col_schema2:
                                    # Use dynamic keys from schema
                                    file1_name = schema['source_files']['file1']
                                    file2_name = schema['source_files']['file2']
                                    st.write(f"**{file1_name} Unmatched:** {len(schema['unmatched_columns'][f'{file1_name}_unmatched'])}")
                                    st.write(f"**{file2_name} Unmatched:** {len(schema['unmatched_columns'][f'{file2_name}_unmatched'])}")
                                
                                # Export options
                                st.subheader("💾 Export Results")
                                
                                # Create download buttons
                                col_export1, col_export2 = st.columns(2)
                                
                                with col_export1:
                                    # Determine the output CSV file name based on input file names
                                    file1_name_no_ext = os.path.splitext(uploaded_file1.name)[0]
                                    file2_name_no_ext = os.path.splitext(uploaded_file2.name)[0]
                                    file2_short = file2_name_no_ext[:10]  # First 10 chars of file 2
                                    file1_ext = os.path.splitext(uploaded_file1.name)[1]  # Extension from first file
                                    
                                    output_csv_name = f"{file1_name_no_ext}_{file2_short}_mapped_only{file1_ext}"
                                    
                                    # Create temporary files for download
                                    with tempfile.NamedTemporaryFile(mode='w', suffix=file1_ext, delete=False) as tmp_csv:
                                        merged_df.to_csv(tmp_csv.name, index=False)
                                        st.download_button(
                                            label="📥 Download Mapped Columns CSV",
                                            data=open(tmp_csv.name, 'rb').read(),
                                            file_name=output_csv_name,
                                            mime="text/csv"
                                        )
                                
                                with col_export2:
                                    # Create appropriate schema file name using the actual input file names
                                    schema_file_name = f"{file1_name_no_ext}_{file2_short}_mapped_only_schema.json"
                                    
                                    # Create temporary file for schema
                                    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_json:
                                        json.dump(schema, tmp_json, indent=2, default=str)
                                        st.download_button(
                                            label="📥 Download Schema JSON",
                                            data=open(tmp_json.name, 'rb').read(),
                                            file_name=schema_file_name,
                                            mime="application/json"
                                        )
                                
                                # Show detailed schema if requested
                                if st.checkbox("Show Detailed Schema"):
                                    st.json(schema)
                            
                            except Exception as e:
                                st.error(f"❌ Error during merge: {str(e)}")
                                st.exception(e)
                    
                    # Option for full data with mapped and unmapped columns
                    if st.button("📈 Generate Full Output (Mapped + Unmapped Columns)", type="secondary"):
                        with st.spinner("Merging files with all columns and generating schema..."):
                            try:
                                merger = CSVMerger()
                                # Include all columns - mapped and unmapped
                                merged_df = merger.merge_csv_files(
                                    st.session_state.df1, 
                                    st.session_state.df2, 
                                    st.session_state.all_matches,
                                    include_unmatched=True,
                                    include_matched_only=False,
                                    file1_name=uploaded_file1.name,
                                    file2_name=uploaded_file2.name
                                )
                                schema = merger.create_schema(
                                    st.session_state.df1.columns.tolist(), 
                                    st.session_state.df2.columns.tolist(), 
                                    st.session_state.all_matches,
                                    file1_name=uploaded_file1.name,
                                    file2_name=uploaded_file2.name
                                )
                                
                                # Update the schema info to reflect all columns
                                st.session_state.merged_df = merged_df
                                st.session_state.schema = schema
                                
                                st.success("✅ Files merged with all columns successfully!")
                                
                                # Show merged preview
                                st.subheader("📈 Merged Data Preview (All Columns)")
                                st.dataframe(merged_df.head(10))
                                
                                # Show schema info
                                st.subheader("📄 Schema Information")
                                col_schema1, col_schema2 = st.columns(2)
                                
                                with col_schema1:
                                    st.write(f"**Total Columns:** {len(merged_df.columns)}")
                                    st.write(f"**Total Matches:** {len(schema['match_confidence_scores'])}")
                                
                                with col_schema2:
                                    # Use dynamic keys from schema
                                    file1_name = schema['source_files']['file1']
                                    file2_name = schema['source_files']['file2']
                                    st.write(f"**{file1_name} Unmatched:** {len(schema['unmatched_columns'][f'{file1_name}_unmatched'])}")
                                    st.write(f"**{file2_name} Unmatched:** {len(schema['unmatched_columns'][f'{file2_name}_unmatched'])}")
                                
                                # Export options for full data
                                st.subheader("💾 Export Full Results")
                                
                                # Create download buttons
                                col_export1, col_export2 = st.columns(2)
                                
                                with col_export1:
                                    # Determine the output CSV file name based on input file names
                                    file1_name_no_ext = os.path.splitext(uploaded_file1.name)[0]
                                    file2_name_no_ext = os.path.splitext(uploaded_file2.name)[0]
                                    file2_short = file2_name_no_ext[:10]  # First 10 chars of file 2
                                    file1_ext = os.path.splitext(uploaded_file1.name)[1]  # Extension from first file
                                    
                                    output_csv_name = f"{file1_name_no_ext}_{file2_short}_full_columns_merged{file1_ext}"
                                    
                                    # Create temporary files for download
                                    with tempfile.NamedTemporaryFile(mode='w', suffix=file1_ext, delete=False) as tmp_csv:
                                        merged_df.to_csv(tmp_csv.name, index=False)
                                        st.download_button(
                                            label="📥 Download Full Merged CSV",
                                            data=open(tmp_csv.name, 'rb').read(),
                                            file_name=output_csv_name,
                                            mime="text/csv"
                                        )
                                
                                with col_export2:
                                    # Create appropriate schema file name using the actual input file names
                                    schema_file_name = f"{file1_name_no_ext}_{file2_short}_full_schema.json"
                                    
                                    # Create temporary file for schema
                                    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as tmp_json:
                                        json.dump(schema, tmp_json, indent=2, default=str)
                                        st.download_button(
                                            label="📥 Download Full Schema JSON",
                                            data=open(tmp_json.name, 'rb').read(),
                                            file_name=schema_file_name,
                                            mime="application/json"
                                        )
                                
                                # Show detailed schema if requested
                                if st.checkbox("Show Detailed Full Schema"):
                                    st.json(schema)
                            
                            except Exception as e:
                                st.error(f"❌ Error during full merge: {str(e)}")
                                st.exception(e)
        
        except Exception as e:
            st.error(f"❌ Error reading CSV files: {str(e)}")
    
    # Show instructions if no files uploaded
    else:
        st.info("👆 Please upload two CSV files to get started")
        
        # Show example of what the tool does
        with st.expander("ℹ️ How this tool works"):
            st.write("""
            This AI-powered tool:
            1. **Uploads** two CSV files with potentially different column names
            2. **Analyzes** column names and sample values using AI embeddings
            3. **Matches** semantically similar columns (e.g., `Expense_Total` ≈ `Actual_Spend`)
            4. **Allows manual matching** of unmatched columns using the visual interface
            5. **Merges** the files based on both AI and manual matches
            6. **Exports** both the merged data and a schema describing the matches
            
            **Example:**
            - File 1 has columns: `Cost_Center`, `Expense_Total`
            - File 2 has columns: `Org_Code`, `Actual_Spend`
            - Tool recognizes: `Cost_Center` !≈ `Org_Code` and `Expense_Total` ≈ `Actual_Spend`
            - You can manually match any remaining unmatched columns
            - Merges the files accordingly
            """)


if __name__ == "__main__":
    main()