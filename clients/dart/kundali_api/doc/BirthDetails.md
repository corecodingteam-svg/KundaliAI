# kundali_api.model.BirthDetails

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**date** | [**DateTime**](DateTime.md) |  | 
**time** | **String** | Local clock time; null when unknown (12:00 is then used) | [optional] 
**timeAccuracy** | [**BirthTimeAccuracy**](BirthTimeAccuracy.md) |  | [optional] 
**place** | [**BirthPlace**](BirthPlace.md) |  | 
**utcOffset** | **String** | Overrides time-zone rules, e.g. +04:51 for pre-1955 Bombay Time | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


