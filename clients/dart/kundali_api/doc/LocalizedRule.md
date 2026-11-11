# kundali_api.model.LocalizedRule

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**ruleId** | **String** |  | 
**family** | **String** |  | 
**nameKey** | **String** |  | 
**nature** | **String** |  | 
**lifeAreas** | **List<String>** |  | [default to const []]
**strength** | **num** |  | 
**weight** | **num** |  | 
**planets** | **List<String>** |  | [default to const []]
**reasons** | [**List<Msg>**](Msg.md) | Why the rule matched (translatable messages) | [default to const []]
**cancelled** | **bool** |  | [optional] [default to false]
**cancellationKeys** | **List<String>** |  | [optional] [default to const []]
**cancellationReasons** | [**List<Msg>**](Msg.md) | Cancelling factors (shown, never hidden) | [optional] [default to const []]
**activation** | [**List<ActivationWindow>**](ActivationWindow.md) |  | [optional] [default to const []]
**source_** | [**ModelSource**](ModelSource.md) |  | 
**name** | **String** |  | 
**familyName** | **String** |  | 
**strengthLevel** | **String** | strong / moderate / weak | 
**interpretation** | **String** |  | 
**timing** | **String** | Next activating dasha period, if any | 
**reasonTexts** | **List<String>** |  | [default to const []]
**cancellationTexts** | **List<String>** |  | [default to const []]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


