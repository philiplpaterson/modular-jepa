-- Run with CheXpert Plus v1.0 as the Redivis dataset scope.
WITH metadata AS (
    SELECT split, path_to_image, COUNT(*) AS metadata_rows
    FROM df_chexpert_plus_240401
    GROUP BY split, path_to_image
), files AS (
    SELECT 'train' AS split, file_name FROM PNG_train
    UNION ALL
    SELECT 'valid' AS split, file_name FROM PNG_valid
), paths AS (
    SELECT split, CONCAT(split, '/', REGEXP_REPLACE(file_name, r'\.png$', '.jpg')) AS path_to_image,
           COUNT(*) AS file_rows
    FROM files
    GROUP BY split, path_to_image
), audit AS (
    SELECT split, SUM(metadata_rows) AS metadata_rows, SUM(file_rows) AS file_rows,
           COUNTIF(metadata_rows = 1 AND file_rows = 1) AS unique_matches,
           COUNTIF(metadata_rows > 1) AS duplicate_metadata_keys,
           COUNTIF(file_rows > 1) AS duplicate_file_keys
    FROM metadata FULL OUTER JOIN paths USING (split, path_to_image)
    GROUP BY split
), studies AS (
    SELECT split, REGEXP_REPLACE(path_to_image, r'/[^/]+$', '') AS study_dir,
           COUNT(*) AS images,
           COUNTIF(frontal_lateral = 'Frontal') AS frontal,
           COUNTIF(frontal_lateral = 'Lateral') AS lateral_images,
           COUNTIF(frontal_lateral = 'Frontal' AND TRIM(section_impression) != '') AS eligible,
           COUNT(DISTINCT NULLIF(TRIM(report), '')) AS reports,
           COUNT(DISTINCT NULLIF(TRIM(section_impression), '')) AS impressions,
           COUNTIF(TRIM(section_impression) != '') AS with_impression,
           COUNTIF(TRIM(section_findings) != '') AS with_findings,
           COUNTIF(TRIM(report) != '') AS with_report,
           COUNT(DISTINCT deid_patient_id) AS patient_ids
    FROM df_chexpert_plus_240401
    GROUP BY split, study_dir
), summary AS (
    SELECT split, COUNT(*) AS studies, COUNTIF(images > 1) AS multi_image,
           SUM(frontal) AS frontal, SUM(lateral_images) AS lateral_images,
           COUNTIF(patient_ids != 1) AS patient_id_issues,
           SUM(with_report) AS with_report, SUM(with_impression) AS with_impression,
           SUM(with_findings) AS with_findings,
           COUNTIF(reports > 1) AS differing_reports,
           COUNTIF(impressions > 1) AS differing_impressions,
           COUNTIF(eligible > 0) AS eligible_studies,
           COUNTIF(eligible > 0 AND impressions = 1) AS consistent_eligible_studies
    FROM studies GROUP BY split
), patients AS (
    SELECT deid_patient_id, COUNTIF(split='valid') AS v, COUNTIF(split='train') AS t
    FROM df_chexpert_plus_240401
    WHERE deid_patient_id IS NOT NULL
    GROUP BY deid_patient_id
), patient_counts AS (
    SELECT COUNTIF(v>0) AS valid_patients, COUNTIF(t>0) AS train_patients,
           COUNTIF(v>0 AND t>0) AS overlapping_patients FROM patients
)
SELECT audit.*, summary.* EXCEPT(split),
       IF(split='valid', valid_patients, train_patients) AS patient_count,
       overlapping_patients
FROM audit JOIN summary USING (split) CROSS JOIN patient_counts
