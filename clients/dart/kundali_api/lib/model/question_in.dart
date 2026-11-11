//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class QuestionIn {
  /// Returns a new [QuestionIn] instance.
  QuestionIn({
    this.text,
    this.topic,
    this.questionType,
    this.rangeMonths,
  });

  String? text;

  /// Chosen topic; overrides the text classifier
  QuestionInTopicEnum? topic;

  /// when / will / period_outlook; default: from the text
  QuestionInQuestionTypeEnum? questionType;

  /// Months to search (default 60, outlook 12)
  ///
  /// Minimum value: 1
  /// Maximum value: 180
  int? rangeMonths;

  @override
  bool operator ==(Object other) => identical(this, other) || other is QuestionIn &&
    other.text == text &&
    other.topic == topic &&
    other.questionType == questionType &&
    other.rangeMonths == rangeMonths;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (text == null ? 0 : text!.hashCode) +
    (topic == null ? 0 : topic!.hashCode) +
    (questionType == null ? 0 : questionType!.hashCode) +
    (rangeMonths == null ? 0 : rangeMonths!.hashCode);

  @override
  String toString() => 'QuestionIn[text=$text, topic=$topic, questionType=$questionType, rangeMonths=$rangeMonths]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
    if (this.text != null) {
      json[r'text'] = this.text;
    } else {
      json[r'text'] = null;
    }
    if (this.topic != null) {
      json[r'topic'] = this.topic;
    } else {
      json[r'topic'] = null;
    }
    if (this.questionType != null) {
      json[r'question_type'] = this.questionType;
    } else {
      json[r'question_type'] = null;
    }
    if (this.rangeMonths != null) {
      json[r'range_months'] = this.rangeMonths;
    } else {
      json[r'range_months'] = null;
    }
    return json;
  }

  /// Returns a new [QuestionIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static QuestionIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "QuestionIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "QuestionIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return QuestionIn(
        text: mapValueOfType<String>(json, r'text'),
        topic: QuestionInTopicEnum.fromJson(json[r'topic']),
        questionType: QuestionInQuestionTypeEnum.fromJson(json[r'question_type']),
        rangeMonths: mapValueOfType<int>(json, r'range_months'),
      );
    }
    return null;
  }

  static List<QuestionIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <QuestionIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = QuestionIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, QuestionIn> mapFromJson(dynamic json) {
    final map = <String, QuestionIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = QuestionIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of QuestionIn-objects as value to a dart map
  static Map<String, List<QuestionIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<QuestionIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = QuestionIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
  };
}

/// Chosen topic; overrides the text classifier
class QuestionInTopicEnum {
  /// Instantiate a new enum with the provided [value].
  const QuestionInTopicEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const marriage = QuestionInTopicEnum._(r'marriage');
  static const careerJob = QuestionInTopicEnum._(r'career_job');
  static const business = QuestionInTopicEnum._(r'business');
  static const financeWealth = QuestionInTopicEnum._(r'finance_wealth');
  static const propertyVehicle = QuestionInTopicEnum._(r'property_vehicle');
  static const foreignTravelSettlement = QuestionInTopicEnum._(r'foreign_travel_settlement');
  static const education = QuestionInTopicEnum._(r'education');
  static const childbirth = QuestionInTopicEnum._(r'childbirth');
  static const relationship = QuestionInTopicEnum._(r'relationship');
  static const legalMatters = QuestionInTopicEnum._(r'legal_matters');
  static const healthWellbeing = QuestionInTopicEnum._(r'health_wellbeing');
  static const generalPeriodOutlook = QuestionInTopicEnum._(r'general_period_outlook');

  /// List of all possible values in this [enum][QuestionInTopicEnum].
  static const values = <QuestionInTopicEnum>[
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

  static QuestionInTopicEnum? fromJson(dynamic value) => QuestionInTopicEnumTypeTransformer().decode(value);

  static List<QuestionInTopicEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <QuestionInTopicEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = QuestionInTopicEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [QuestionInTopicEnum] to String,
/// and [decode] dynamic data back to [QuestionInTopicEnum].
class QuestionInTopicEnumTypeTransformer {
  factory QuestionInTopicEnumTypeTransformer() => _instance ??= const QuestionInTopicEnumTypeTransformer._();

  const QuestionInTopicEnumTypeTransformer._();

  String encode(QuestionInTopicEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a QuestionInTopicEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  QuestionInTopicEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'marriage': return QuestionInTopicEnum.marriage;
        case r'career_job': return QuestionInTopicEnum.careerJob;
        case r'business': return QuestionInTopicEnum.business;
        case r'finance_wealth': return QuestionInTopicEnum.financeWealth;
        case r'property_vehicle': return QuestionInTopicEnum.propertyVehicle;
        case r'foreign_travel_settlement': return QuestionInTopicEnum.foreignTravelSettlement;
        case r'education': return QuestionInTopicEnum.education;
        case r'childbirth': return QuestionInTopicEnum.childbirth;
        case r'relationship': return QuestionInTopicEnum.relationship;
        case r'legal_matters': return QuestionInTopicEnum.legalMatters;
        case r'health_wellbeing': return QuestionInTopicEnum.healthWellbeing;
        case r'general_period_outlook': return QuestionInTopicEnum.generalPeriodOutlook;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [QuestionInTopicEnumTypeTransformer] instance.
  static QuestionInTopicEnumTypeTransformer? _instance;
}


/// when / will / period_outlook; default: from the text
class QuestionInQuestionTypeEnum {
  /// Instantiate a new enum with the provided [value].
  const QuestionInQuestionTypeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const when_ = QuestionInQuestionTypeEnum._(r'when');
  static const will = QuestionInQuestionTypeEnum._(r'will');
  static const periodOutlook = QuestionInQuestionTypeEnum._(r'period_outlook');

  /// List of all possible values in this [enum][QuestionInQuestionTypeEnum].
  static const values = <QuestionInQuestionTypeEnum>[
    when_,
    will,
    periodOutlook,
  ];

  static QuestionInQuestionTypeEnum? fromJson(dynamic value) => QuestionInQuestionTypeEnumTypeTransformer().decode(value);

  static List<QuestionInQuestionTypeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <QuestionInQuestionTypeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = QuestionInQuestionTypeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [QuestionInQuestionTypeEnum] to String,
/// and [decode] dynamic data back to [QuestionInQuestionTypeEnum].
class QuestionInQuestionTypeEnumTypeTransformer {
  factory QuestionInQuestionTypeEnumTypeTransformer() => _instance ??= const QuestionInQuestionTypeEnumTypeTransformer._();

  const QuestionInQuestionTypeEnumTypeTransformer._();

  String encode(QuestionInQuestionTypeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a QuestionInQuestionTypeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  QuestionInQuestionTypeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'when': return QuestionInQuestionTypeEnum.when_;
        case r'will': return QuestionInQuestionTypeEnum.will;
        case r'period_outlook': return QuestionInQuestionTypeEnum.periodOutlook;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [QuestionInQuestionTypeEnumTypeTransformer] instance.
  static QuestionInQuestionTypeEnumTypeTransformer? _instance;
}


