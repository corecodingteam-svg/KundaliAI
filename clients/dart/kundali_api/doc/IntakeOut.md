# kundali_api.model.IntakeOut

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**topic** | **String** |  | 
**topicName** | **String** |  | 
**questionType** | **String** |  | 
**questionTypeName** | **String** |  | 
**timeRangeMonths** | **int** |  | 
**confidence** | **String** | low = the topic is unclear; the app shows topic_choices | 
**source_** | **String** |  | 
**needsTopic** | **bool** |  | 
**matched** | **List<String>** | Keywords that matched | [default to const []]
**past** | **bool** | The question asks about something that already happened (use the past-event validation flow) | [optional] [default to false]

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


