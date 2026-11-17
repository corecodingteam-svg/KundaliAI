# kundali_api.model.WindowOut

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**rank** | **int** |  | 
**start** | [**DateTime**](DateTime.md) | First day of the first month | 
**end** | [**DateTime**](DateTime.md) | Last day of the last month | 
**startMonth** | **String** |  | 
**endMonth** | **String** |  | 
**period** | **String** | Month range in the response language | 
**score** | **int** | Relative score (50 = a typical month) | 
**confidence** | **String** |  | 
**confidenceLabel** | **String** |  | 
**closeToBest** | **bool** | Scores within the tie margin of window #1: the order is not meaningful | [optional] [default to false]
**reasons** | [**List<ReasonOut>**](ReasonOut.md) |  | [default to const []]
**predictionId** | **String** |  | 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


