# kundali_api.model.SaturnPhase

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**kind** | **String** |  | 
**phase** | **int** | Sade Sati phase 1 (12th), 2 (1st), 3 (2nd) | [optional] 
**start** | [**DateTime**](DateTime.md) |  | 
**end** | [**DateTime**](DateTime.md) |  | 
**segments** | [**List<SaturnSegment>**](SaturnSegment.md) | Sign-by-sign stays, including retrograde exits and re-entries | [optional] [default to const []]
**retrogradePeriods** | [**List<TimeWindow>**](TimeWindow.md) | Saturn's retrograde spans overlapping this period (clipped) | [optional] [default to const []]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


