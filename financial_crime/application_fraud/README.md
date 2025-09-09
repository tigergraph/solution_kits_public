# Narratives
Application fraud detection identifies and prevents unauthorized or deceptive financial applications in real-time. It analyzes shared PII attributes between Applications to detect anomalies and suspicious activity indicative of fraud. TigerGraph models complex relationships and patterns among entities such as shared Name, DOB, Email, Phone, Address, IP, ID, Device, Party, Account, and Card. This enables detection of fraudulent networks and patterns that may be difficult to uncover using traditional relational databases. Using graph algorithms enable organizations to detect and respond to fraudulent transactions quickly and efficiently, ultimately reducing financial losses and protecting consumers from fraudulent activity.

# Components
This repository includes multiple components:

- `data` - Sample data.
- `load_jobs` - Scripts for data loading tasks.
- `meta` - Solution Kit metadata.
- `queries` - Collection of GSQL queries.
- `schema` - Definition of database schema.
- `readme.md` - This usage guide.
- `setup.sh` - Automated setup script.

# Instructions

The `setup.sh` script is designed to streamline the initial setup process by sequentially executing the following steps:

1. **Schema Creation**: Initiates the schema creation process using the `schema/create_schema.gsql` script. This schema is a subset of the Super Schema in financial_crime/library.
2. **Data Loading**: Load data into the schema by running the data loading job with the `loading_job/load_data.gsql` script.
3. **Query Installation**: Completes the setup by installing necessary queries through the `queries/install_queries.sh` script.

## Installation Note for Queries

When installing the queries there are **queries** that require special attention:

- `match_application_entities` and `incremental_match_application_entities`.

These queries have weights for each PII attribute and threshold parameters used by the weighted WCC matching process.  

  - FLOAT Application_Full_Name_weight = 0.2
  - FLOAT Application_DOB_weight = 0.2
  - FLOAT Application_Email_weight = 0.2
  - FLOAT Application_Phone_weight = 0.2
  - FLOAT Application_Address_weight = 0.2
  - FLOAT Application_IP_weight = 0.2
  - FLOAT Application_ID_weight = 1.0
  - FLOAT Application_Device_weight = 1.0
  - FLOAT Application_Party_weight = 1.0
  - FLOAT Application_Account_weight = 1.0
  - FLOAT Application_Card_weight = 1.0
  - FLOAT threshold = 1.0

When an Application matches another Application through shared PII attribute(s) the respective weight(s) will accumulate and any accumulated weights equal or over threshold is considered a match.  For example if device id has a weight of 1.0 and the threshold is 1.0 then any single matching device id between any Applications will cause those respective Applications to be put into the same Connected_Component community.  If device id has a weight of 0.5 and threshold is 1.0 then it would require at least two shared device ids between any Applications to match etc.  Default weights and thresholds are assigned to these queries but should be adapted if there are different business rules for matching required to satisfy.

## Query Execution Order and Explanations

### Step 1: Insert Edges between Matching Applications

After loading historical Application and PII data and configuring wcc weights for matching run `match_application_entities` to perform matching on the entire graph.

### Step 2: Form Communities

Run `unify_application_entities` to associate all matched Applications from Step 1 into a Connected_Component community.

Subsequent queries can be run following the completion of the aforementioned two.

### Step 3: Feature Engineering Queries

The feature engineering queries generate feature values to test and train the downstream ML model. These queries aggregate the following graph features as bulk CSV file output for all Applications in the graph:

`batch_application_cc_features`

Application, Application.is_fraud, Application Connected_Component, Application nodes in Connected_Component, Fraud Application Nodes in Connected_Component, distinct PII nodes in Connected_Component, number of Application nodes in Connected_Component connected by PII, number of Application nodes in Connected_Component only connected by PII.  PII includes Name, DOB, Email, Phone, Address, IP, ID, Device, Party, Account, and Card vertices.

`batch_application_distance_and_path`

Application, Application.is_fraud, Application Connected_Component, Fraud Application, Fraud Application Connected_Component, Degree of Connection from Application to Fraud Application, Path of Connection from Application to Fraud Application.

### Step 4: Add New Applications and Detect Fraud in Real-Time

As new Applications get submitted these can be added to the graph and associated to a Connected_Component community in near real time using `incremental_application_match` query accepting a JSON payload containing all Application and PII data including Name, DOB, Email, Phone, Address, IP, ID, Device, Party, Account, and Card vertices.  It's typical to have consistent weight and threshold settings between this and the former `match_application_entities` query for consistent matching behavior.

Raw Request Example

  http://18.217.164.69:14240/restpp/query/Application_Fraud/incremental_application_match

  input={"application": "6f9e1ca5-e60c-48fd-a1c1-03d13348f888", "created_at": "2024-04-17 11:15:26.076265", "status": "740e989a-3614-427b-b3b0-21fc96ce2fc4", "line_of_credit": "9884.82", "annual_percentage_rate": "36.06", "fraud": true, "product": "414882cd-3fcb-42ef-8ee6-0423ce526124", "name": "3a58b7ce-33cb-46c2-ab65-527e1334927b", "dob": "a1d4472b-0f3c-4465-82a0-e2f889138989", "email": "18baaf68-12de-4291-8fae-8df7f2bf6026", "phone_numbers": [{"type": "mobile", "id": "5ed411af-e38c-4e97-b657-25017695148a"}, {"type": "landline", "id": "60669163-67e7-4e0e-a46b-2c25bdd0ee6b"}], "addresses": [{"type": "mailing", "line_1": "61d2bd45-57f1-4b3c-98a9-265cbcefdead", "line_2": "ed7020ae-35ef-4aae-a13d-3513222fcc50", "city": "fd1e10fb-91e4-4ecf-9ec1-afb2280dfbb5", "state": "694d083b-7006-4561-a2c1-913d80831ba7", "zipcode": "5b8eafe4-01c0-4b1e-8024-595ac6969a7c", "county": "fb4b12a7-bc0e-47cc-852f-ff7da7e61d66", "country": "US"}, {"type": "physical", "line_1": "8f1a04ed-ef4a-4324-8321-be3fe85f17da", "line_2": "e9a58e29-68cd-4e35-a43b-f28914c56e5a", "city": "13cf8f10-814b-4db6-930d-c0a162ef24f1", "state": "d8d7e179-5bb7-4cde-8fb5-97f0e9e55bde", "zipcode": "ff1456dd-b2f8-4c55-9dcc-e2b13b42d05b", "county": "6ba0eec9-4e72-45f1-91aa-1fd246d7400c", "country": "US"}], "ip_address": "83f7dc2f-928c-48a7-b157-0c50572071aa", "ids": [{"type": "Passport", "id": "36f26ab2-35ba-4361-b719-964ae23283b4"}, {"type": "Driver's License Number", "id": "8cefe5da-9f83-4013-a1e8-2e59108726c7"}], "device_id": "7a1f0167-1004-4d6c-8411-e38e414a6129", "party": "00cb01dc-e3e3-492d-b1fe-7c225ba3dde1", "accounts": [{"type": "savings", "id": "fb08e35b-b428-4840-8800-c0f841e7650e"}, {"type": "checking", "id": "3f41189c-b55b-4ec5-b073-182f9f87ceee"}], "cards": [{"type": "credit_card", "id": 241556}, {"type": "debit_card", "id": 278916}]}

Response

  {'Application': '6f9e1ca5-e60c-48fd-a1c1-03d13348f888', 'entity_resolution': True}

If the entity_resolution response is True the incoming Application was successfully able to be matched with the historical Application dataset using the matching logic.  The `distance_and_path_to_fraud_account` and `get_application_cc_features` queries can be called to retrieve the graph features to augment the downstream ML decision model in near real time.  

  http://18.217.164.69:14240/restpp/query/Application_Fraud/distance_and_path_to_fraud_application

  {"version":{"edition":"enterprise","api":"v2","schema":59},"error":false,"message":"","results":[{"result":[{"v_id":"31aeadde-d12a-486d-b2b4-a217daa9404d","v_type":"Application","attributes":{"input_application_id":"fa881c0a-adff-42d5-adf5-19de0cbe3547","input_application_id_cc":"675282944","degree_of_connection":2,"is_fraud":true,"application_id":"31aeadde-d12a-486d-b2b4-a217daa9404d","application_id_cc":"675282944","path_of_connection":["Device"]}}]}]}

  http://18.217.164.69:14240/restpp/query/Application_Fraud/get_application_cc_features

  {"version":{"edition":"enterprise","api":"v2","schema":59},"error":false,"message":"","results":[{"result":[{"v_id":"31aeadde-d12a-486d-b2b4-a217daa9404d","v_type":"Application","attributes":{"connectedComponentID":643825664,"total_cc_nodes":2,"fraud_applications_in_cc":2,"name_distinct_in_cc":2,"name_number_nodes":0,"name_number_nodes_only_connected":0,"dob_distinct_in_cc":2,"dob_number_nodes":0,"dob_number_nodes_only_connected":0,"email_distinct_in_cc":2,"email_number_nodes":0,"email_number_nodes_only_connected":0,"phone_distinct_in_cc":4,"phone_number_nodes":0,"phone_number_nodes_only_connected":0,"address_distinct_in_cc":4,"address_number_nodes":0,"address_number_nodes_only_connected":0,"ip_distinct_in_cc":2,"ip_number_nodes":0,"ip_number_nodes_only_connected":0,"id_distinct_in_cc":4,"id_number_nodes":0,"id_number_nodes_only_connected":0,"device_distinct_in_cc":1,"device_number_nodes":0,"device_number_nodes_only_connected":0,"party_distinct_in_cc":0,"party_number_nodes":0,"party_number_nodes_only_connected":0,"account_distinct_in_cc":4,"account_number_nodes":0,"account_number_nodes_only_connected":0,"card_distinct_in_cc":4,"card_number_nodes":0,"card_number_nodes_only_connected":0}},{"v_id":"fa881c0a-adff-42d5-adf5-19de0cbe3547","v_type":"Application","attributes":{"connectedComponentID":643825664,"total_cc_nodes":2,"fraud_applications_in_cc":2,"name_distinct_in_cc":2,"name_number_nodes":0,"name_number_nodes_only_connected":0,"dob_distinct_in_cc":2,"dob_number_nodes":0,"dob_number_nodes_only_connected":0,"email_distinct_in_cc":2,"email_number_nodes":0,"email_number_nodes_only_connected":0,"phone_distinct_in_cc":4,"phone_number_nodes":0,"phone_number_nodes_only_connected":0,"address_distinct_in_cc":4,"address_number_nodes":0,"address_number_nodes_only_connected":0,"ip_distinct_in_cc":2,"ip_number_nodes":0,"ip_number_nodes_only_connected":0,"id_distinct_in_cc":4,"id_number_nodes":0,"id_number_nodes_only_connected":0,"device_distinct_in_cc":1,"device_number_nodes":0,"device_number_nodes_only_connected":0,"party_distinct_in_cc":0,"party_number_nodes":0,"party_number_nodes_only_connected":0,"account_distinct_in_cc":4,"account_number_nodes":0,"account_number_nodes_only_connected":0,"card_distinct_in_cc":4,"card_number_nodes":0,"card_number_nodes_only_connected":0}}]}]}

If entity_resolution is False the incoming Application was not able to be matched with the historical Application dataset and the same respective Application should be sent to `incremental_unify_entity` query so it's eligible for matching against future Applications in near real time.

## Mock Data

The `data` folder is populated with sample data files.  These files are crafted for testing and demonstration purposes.

## ML Model and Insights Application
You can find the instructions for training the ML model and its performance metrics within the documentation located in the model folder. The Insights Applications are available as JSON files in the meta folder.
