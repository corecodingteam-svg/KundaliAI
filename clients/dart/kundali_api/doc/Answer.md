# kundali_api.model.Answer

## Load the model package
```dart
import 'package:kundali_api/api.dart';
```

## Properties
Name | Type | Description | Notes
------------ | ------------- | ------------- | -------------
**questionId** | **String** |  | 
**text** | **String** | The question as asked (absent when only a topic was chosen) | 
**language** | **String** |  | 
**asOf** | [**DateTime**](DateTime.md) | The search starts with the following month | 
**intake** | [**IntakeOut**](IntakeOut.md) |  | 
**topicChoices** | [**List<TopicChoice>**](TopicChoice.md) | Topics to choose from when intake.needs_topic is true | [default to const []]
**refused** | **bool** | True for sensitive or out-of-scope questions | 
**refusalKey** | **String** |  | 
**refusal** | **String** |  | 
**rangeStart** | [**DateTime**](DateTime.md) |  | 
**rangeEnd** | [**DateTime**](DateTime.md) |  | 
**summary** | **String** |  | 
**likelihood** | [**LikelihoodOut**](LikelihoodOut.md) |  | 
**windows** | [**List<WindowOut>**](WindowOut.md) |  | [default to const []]
**delayingFactors** | [**List<DelayOut>**](DelayOut.md) |  | [default to const []]
**monthlyScores** | [**List<MonthOut>**](MonthOut.md) |  | [default to const []]
**predictionIds** | **List<String>** |  | [default to const []]
**working** | [**Working**](Working.md) |  | [optional] 
**versions** | [**QuestionVersions**](QuestionVersions.md) |  | 
**disclaimer** | **String** |  | 
**about** | **String** | family = asked on one of the user's saved family profiles; same rules and disclaimer | [optional] 

[[Back to Model list]](../README.md#documentation-for-models) [[Back to API list]](../README.md#documentation-for-api-endpoints) [[Back to README]](../README.md)


