# kundali_api.model.KootaResult

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**koota** | **String** |  | 
**points** | **num** | Displayed score (raw or after cancellation, per settings) | 
**rawScore** | **num** | Score before any dosha cancellation | 
**scoreAfterCancellation** | **num** | Full points if the dosha is cancelled | 
**maxPoints** | **num** |  | 
**explanationKey** | **String** | i18n key, e.g. matching.nadi.same | 
**params** | **Map<String, String>** | Values for the i18n message (keys, not text) | [default to const {}]
**dosha** | **bool** |  | [optional] [default to false]
**cancelled** | **bool** |  | [optional] [default to false]
**cancellationKeys** | **List<String>** |  | [optional] [default to const []]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


