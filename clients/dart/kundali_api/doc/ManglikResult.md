# kundali_api.model.ManglikResult

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**manglik** | **bool** | Present and not cancelled | 
**present** | **bool** | Mars in a Manglik house from at least one reference | 
**severity** | **String** | none: not present; mild: from one reference; strong: from two or three (before cancellations) | 
**statusKey** | **String** | Calm i18n wording key, e.g. manglik.status.mild | 
**fromReferences** | **List<String>** |  | [default to const []]
**marsHouses** | **Map<String, int>** | Mars's house from each reference | [default to const {}]
**cancelled** | **bool** |  | 
**cancellationKeys** | **List<String>** |  | [default to const []]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


