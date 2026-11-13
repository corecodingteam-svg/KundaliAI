//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class IntakeOut {
  /// Returns a new [IntakeOut] instance.
  IntakeOut({
    required this.topic,
    required this.topicName,
    required this.questionType,
    required this.questionTypeName,
    required this.timeRangeMonths,
    required this.confidence,
    required this.source_,
    required this.needsTopic,
    this.matched = const [],
    this.past = false,
  });

  IntakeOutTopicEnum? topic;

  String? topicName;

  IntakeOutQuestionTypeEnum questionType;

  String questionTypeName;

  /// Minimum value: 1
  /// Maximum value: 180
  int timeRangeMonths;

  /// low = the topic is unclear; the app shows topic_choices
  IntakeOutConfidenceEnum confidence;

  IntakeOutSource_Enum source_;

  bool needsTopic;

  /// Keywords that matched
  List<String> matched;

  /// The question asks about something that already happened (use the past-event validation flow)
  bool past;

  @override
  bool operator ==(Object other) => identical(this, other) || other is IntakeOut &&
    other.topic == topic &&
    other.topicName == topicName &&
    other.questionType == questionType &&
    other.questionTypeName == questionTypeName &&
    other.timeRangeMonths == timeRangeMonths &&
    other.confidence == confidence &&
    other.source_ == source_ &&
    other.needsTopic == needsTopic &&
    _deepEquality.equals(other.matched, matched) &&
    other.past == past;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (topic == null ? 0 : topic!.hashCode) +
    (topicName == null ? 0 : topicName!.hashCode) +
    (questionType.hashCode) +
    (questionTypeName.hashCode) +
    (timeRangeMonths.hashCode) +
    (confidence.hashCode) +
    (source_.hashCode) +
    (needsTopic.hashCode) +
    (matched.hashCode) +
    (past.hashCode);

  @override
  String toString() => 'IntakeOut[topic=$topic, topicName=$topicName, questionType=$questionType, questionTypeName=$questionTypeName, timeRangeMonths=$timeRangeMonths, confidence=$confidence, source_=$source_, needsTopic=$needsTopic, matched=$matched, past=$past]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.topic != null) {
      json[r'topic'] = this.topic;
    } else {
      json[r'topic'] = null;
    }
    if (this.topicName != null) {
      json[r'topic_name'] = this.topicName;
    } else {
      json[r'topic_name'] = null;
    }
      json[r'question_type'] = this.questionType;
      json[r'question_type_name'] = this.questionTypeName;
      json[r'time_range_months'] = this.timeRangeMonths;
      json[r'confidence'] = this.confidence;
      json[r'source'] = this.source_;
      json[r'needs_topic'] = this.needsTopic;
      json[r'matched'] = this.matched;
      json[r'past'] = this.past;
    return json;
  }

  /// Returns a new [IntakeOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static IntakeOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "IntakeOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "IntakeOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return IntakeOut(
        topic: IntakeOutTopicEnum.fromJson(json[r'topic']),
        topicName: mapValueOfType<String>(json, r'topic_name'),
        questionType: IntakeOutQuestionTypeEnum.fromJson(json[r'question_type'])!,
        questionTypeName: mapValueOfType<String>(json, r'question_type_name')!,
        timeRangeMonths: mapValueOfType<int>(json, r'time_range_months')!,
        confidence: IntakeOutConfidenceEnum.fromJson(json[r'confidence'])!,
        source_: IntakeOutSource_Enum.fromJson(json[r'source'])!,
        needsTopic: mapValueOfType<bool>(json, r'needs_topic')!,
        matched: json[r'matched'] is Iterable
            ? (json[r'matched'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        past: mapValueOfType<bool>(json, r'past') ?? false,
      );
    }
    return null;
  }

  static List<IntakeOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <IntakeOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = IntakeOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, IntakeOut> mapFromJson(dynamic json) {
    final map = <String, IntakeOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = IntakeOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of IntakeOut-objects as value to a dart map
  static Map<String, List<IntakeOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<IntakeOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = IntakeOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'topic',
    'topic_name',
    'question_type',
    'question_type_name',
    'time_range_months',
    'confidence',
    'source',
    'needs_topic',
    'matched',
  };
}


class IntakeOutTopicEnum {
  /// Instantiate a new enum with the provided [value].
  const IntakeOutTopicEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const marriage = IntakeOutTopicEnum._(r'marriage');
  static const careerJob = IntakeOutTopicEnum._(r'career_job');
  static const business = IntakeOutTopicEnum._(r'business');
  static const financeWealth = IntakeOutTopicEnum._(r'finance_wealth');
  static const propertyVehicle = IntakeOutTopicEnum._(r'property_vehicle');
  static const foreignTravelSettlement = IntakeOutTopicEnum._(r'foreign_travel_settlement');
  static const education = IntakeOutTopicEnum._(r'education');
  static const childbirth = IntakeOutTopicEnum._(r'childbirth');
  static const relationship = IntakeOutTopicEnum._(r'relationship');
  static const legalMatters = IntakeOutTopicEnum._(r'legal_matters');
  static const healthWellbeing = IntakeOutTopicEnum._(r'health_wellbeing');
  static const generalPeriodOutlook = IntakeOutTopicEnum._(r'general_period_outlook');

  /// List of all possible values in this [enum][IntakeOutTopicEnum].
  static const values = <IntakeOutTopicEnum>[
    marriage,
    careerJob,
    business,
    financeWealth,
    propertyVehicle,
    foreignTravelSettlement,
    education,
    childbirth,
    relationship,
    legalMatters,
    healthWellbeing,
    generalPeriodOutlook,
  ];

  static IntakeOutTopicEnum? fromJson(dynamic value) => IntakeOutTopicEnumTypeTransformer().decode(value);

  static List<IntakeOutTopicEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <IntakeOutTopicEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = IntakeOutTopicEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [IntakeOutTopicEnum] to String,
/// and [decode] dynamic data back to [IntakeOutTopicEnum].
class IntakeOutTopicEnumTypeTransformer {
  factory IntakeOutTopicEnumTypeTransformer() => _instance ??= const IntakeOutTopicEnumTypeTransformer._();

  const IntakeOutTopicEnumTypeTransformer._();

  String encode(IntakeOutTopicEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a IntakeOutTopicEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  IntakeOutTopicEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'marriage': return IntakeOutTopicEnum.marriage;
        case r'career_job': return IntakeOutTopicEnum.careerJob;
        case r'business': return IntakeOutTopicEnum.business;
        case r'finance_wealth': return IntakeOutTopicEnum.financeWealth;
        case r'property_vehicle': return IntakeOutTopicEnum.propertyVehicle;
        case r'foreign_travel_settlement': return IntakeOutTopicEnum.foreignTravelSettlement;
        case r'education': return IntakeOutTopicEnum.education;
        case r'childbirth': return IntakeOutTopicEnum.childbirth;
        case r'relationship': return IntakeOutTopicEnum.relationship;
        case r'legal_matters': return IntakeOutTopicEnum.legalMatters;
        case r'health_wellbeing': return IntakeOutTopicEnum.healthWellbeing;
        case r'general_period_outlook': return IntakeOutTopicEnum.generalPeriodOutlook;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [IntakeOutTopicEnumTypeTransformer] instance.
  static IntakeOutTopicEnumTypeTransformer? _instance;
}



class IntakeOutQuestionTypeEnum {
  /// Instantiate a new enum with the provided [value].
  const IntakeOutQuestionTypeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const when_ = IntakeOutQuestionTypeEnum._(r'when');
  static const will = IntakeOutQuestionTypeEnum._(r'will');
  static const periodOutlook = IntakeOutQuestionTypeEnum._(r'period_outlook');

  /// List of all possible values in this [enum][IntakeOutQuestionTypeEnum].
  static const values = <IntakeOutQuestionTypeEnum>[
    when_,
    will,
    periodOutlook,
  ];

  static IntakeOutQuestionTypeEnum? fromJson(dynamic value) => IntakeOutQuestionTypeEnumTypeTransformer().decode(value);

  static List<IntakeOutQuestionTypeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <IntakeOutQuestionTypeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = IntakeOutQuestionTypeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [IntakeOutQuestionTypeEnum] to String,
/// and [decode] dynamic data back to [IntakeOutQuestionTypeEnum].
class IntakeOutQuestionTypeEnumTypeTransformer {
  factory IntakeOutQuestionTypeEnumTypeTransformer() => _instance ??= const IntakeOutQuestionTypeEnumTypeTransformer._();

  const IntakeOutQuestionTypeEnumTypeTransformer._();

  String encode(IntakeOutQuestionTypeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a IntakeOutQuestionTypeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  IntakeOutQuestionTypeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'when': return IntakeOutQuestionTypeEnum.when_;
        case r'will': return IntakeOutQuestionTypeEnum.will;
        case r'period_outlook': return IntakeOutQuestionTypeEnum.periodOutlook;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [IntakeOutQuestionTypeEnumTypeTransformer] instance.
  static IntakeOutQuestionTypeEnumTypeTransformer? _instance;
}


/// low = the topic is unclear; the app shows topic_choices
class IntakeOutConfidenceEnum {
  /// Instantiate a new enum with the provided [value].
  const IntakeOutConfidenceEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const high = IntakeOutConfidenceEnum._(r'high');
  static const low = IntakeOutConfidenceEnum._(r'low');

  /// List of all possible values in this [enum][IntakeOutConfidenceEnum].
  static const values = <IntakeOutConfidenceEnum>[
    high,
    low,
  ];

  static IntakeOutConfidenceEnum? fromJson(dynamic value) => IntakeOutConfidenceEnumTypeTransformer().decode(value);

  static List<IntakeOutConfidenceEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <IntakeOutConfidenceEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = IntakeOutConfidenceEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [IntakeOutConfidenceEnum] to String,
/// and [decode] dynamic data back to [IntakeOutConfidenceEnum].
class IntakeOutConfidenceEnumTypeTransformer {
  factory IntakeOutConfidenceEnumTypeTransformer() => _instance ??= const IntakeOutConfidenceEnumTypeTransformer._();

  const IntakeOutConfidenceEnumTypeTransformer._();

  String encode(IntakeOutConfidenceEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a IntakeOutConfidenceEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  IntakeOutConfidenceEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'high': return IntakeOutConfidenceEnum.high;
        case r'low': return IntakeOutConfidenceEnum.low;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [IntakeOutConfidenceEnumTypeTransformer] instance.
  static IntakeOutConfidenceEnumTypeTransformer? _instance;
}



class IntakeOutSource_Enum {
  /// Instantiate a new enum with the provided [value].
  const IntakeOutSource_Enum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const keywords = IntakeOutSource_Enum._(r'keywords');
  static const llm = IntakeOutSource_Enum._(r'llm');
  static const user = IntakeOutSource_Enum._(r'user');

  /// List of all possible values in this [enum][IntakeOutSource_Enum].
  static const values = <IntakeOutSource_Enum>[
    keywords,
    llm,
    user,
  ];

  static IntakeOutSource_Enum? fromJson(dynamic value) => IntakeOutSource_EnumTypeTransformer().decode(value);

  static List<IntakeOutSource_Enum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <IntakeOutSource_Enum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = IntakeOutSource_Enum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [IntakeOutSource_Enum] to String,
/// and [decode] dynamic data back to [IntakeOutSource_Enum].
class IntakeOutSource_EnumTypeTransformer {
  factory IntakeOutSource_EnumTypeTransformer() => _instance ??= const IntakeOutSource_EnumTypeTransformer._();

  const IntakeOutSource_EnumTypeTransformer._();

  String encode(IntakeOutSource_Enum data) => data.value;

  /// Decodes a [dynamic value][data] to a IntakeOutSource_Enum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  IntakeOutSource_Enum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'keywords': return IntakeOutSource_Enum.keywords;
        case r'llm': return IntakeOutSource_Enum.llm;
        case r'user': return IntakeOutSource_Enum.user;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [IntakeOutSource_EnumTypeTransformer] instance.
  static IntakeOutSource_EnumTypeTransformer? _instance;
}


