# kundali_api.model.MatchingSettings

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**nadiCancellations** | **List<String>** | Enabled Nadi dosha cancellation rules | [optional] [default to const []]
**bhakootCancellations** | **List<String>** | Enabled Bhakoot dosha cancellation rules | [optional] [default to const []]
**displayScore** | **String** | Which score `points`/`total` show for a cancelled Nadi/Bhakoot dosha | [optional] 
**manglikHouses** | **List<int>** |  | [optional] [default to const []]
**manglikReferences** | **List<String>** |  | [optional] [default to const []]
**manglikCancellations** | **List<String>** | Enabled per-chart Manglik cancellation rules | [optional] [default to const []]
**cancelManglikIfBoth** | **bool** |  | [optional] [default to true]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


