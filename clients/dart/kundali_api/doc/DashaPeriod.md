# kundali_api.model.DashaPeriod

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**system** | [**DashaSystem**](DashaSystem.md) |  | 
**level** | **int** |  | 
**lord** | [**Planet**](Planet.md) | Ruling planet (for Yogini: the yogini's planet) | 
**name** | **String** | Planet key, or yogini key for Yogini dasha | 
**path** | **List<String>** | Names from Maha down to this period | [default to const []]
**start** | [**DateTime**](DateTime.md) | UTC, inclusive | 
**end** | [**DateTime**](DateTime.md) | UTC, exclusive | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


