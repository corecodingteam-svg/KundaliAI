# kundali_api.model.ReportRule

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**ruleId** | **String** |  | 
**name** | **String** |  | 
**strength** | **num** |  | 
**strengthLevel** | **String** | strong / moderate / weak / cancelled | 
**cancelled** | **bool** |  | 
**notable** | **bool** |  | 
**secondary** | **bool** | Shown, never notable (e.g. Mahapurusha from the Moon) | 
**planets** | **List<String>** |  | [default to const []]
**reasons** | **List<String>** |  | [default to const []]
**cancellations** | **List<String>** |  | [default to const []]
**interpretation** | **String** |  | 
**timing** | **String** | Next activating dasha period, if any | 
**source_** | **String** |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


