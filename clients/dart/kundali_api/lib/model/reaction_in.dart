//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class ReactionIn {
  /// Returns a new [ReactionIn] instance.
  ReactionIn({
    required this.scope,
    this.moonSign,
    this.profileId,
    required this.period,
    required this.startDate,
    required this.reaction,
  });

  ReactionInScopeEnum scope;

  /// For scope=sign
  ///
  /// Minimum value: 1
  /// Maximum value: 12
  int? moonSign;

  /// For scope=profile
  String? profileId;

  ReactionInPeriodEnum period;

  /// First day of the horoscope period
  DateTime startDate;

  ReactionInReactionEnum reaction;

  @override
  bool operator ==(Object other) => identical(this, other) || other is ReactionIn &&
    other.scope == scope &&
    other.moonSign == moonSign &&
    other.profileId == profileId &&
    other.period == period &&
    other.startDate == startDate &&
    other.reaction == reaction;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (scope.hashCode) +
    (moonSign == null ? 0 : moonSign!.hashCode) +
    (profileId == null ? 0 : profileId!.hashCode) +
    (period.hashCode) +
    (startDate.hashCode) +
    (reaction.hashCode);

  @override
  String toString() => 'ReactionIn[scope=$scope, moonSign=$moonSign, profileId=$profileId, period=$period, startDate=$startDate, reaction=$reaction]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'scope'] = this.scope;
    if (this.moonSign != null) {
      json[r'moon_sign'] = this.moonSign;
    } else {
      json[r'moon_sign'] = null;
    }
    if (this.profileId != null) {
      json[r'profile_id'] = this.profileId;
    } else {
      json[r'profile_id'] = null;
    }
      json[r'period'] = this.period;
      json[r'start_date'] = _dateFormatter.format(this.startDate.toUtc());
      json[r'reaction'] = this.reaction;
    return json;
  }

  /// Returns a new [ReactionIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static ReactionIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "ReactionIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "ReactionIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return ReactionIn(
        scope: ReactionInScopeEnum.fromJson(json[r'scope'])!,
        moonSign: mapValueOfType<int>(json, r'moon_sign'),
        profileId: mapValueOfType<String>(json, r'profile_id'),
        period: ReactionInPeriodEnum.fromJson(json[r'period'])!,
        startDate: mapDateTime(json, r'start_date', r'')!,
        reaction: ReactionInReactionEnum.fromJson(json[r'reaction'])!,
      );
    }
    return null;
  }

  static List<ReactionIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, ReactionIn> mapFromJson(dynamic json) {
    final map = <String, ReactionIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = ReactionIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of ReactionIn-objects as value to a dart map
  static Map<String, List<ReactionIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<ReactionIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = ReactionIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'scope',
    'period',
    'start_date',
    'reaction',
  };
}


class ReactionInScopeEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionInScopeEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const sign = ReactionInScopeEnum._(r'sign');
  static const profile = ReactionInScopeEnum._(r'profile');

  /// List of all possible values in this [enum][ReactionInScopeEnum].
  static const values = <ReactionInScopeEnum>[
    sign,
    profile,
  ];

  static ReactionInScopeEnum? fromJson(dynamic value) => ReactionInScopeEnumTypeTransformer().decode(value);

  static List<ReactionInScopeEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionInScopeEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionInScopeEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionInScopeEnum] to String,
/// and [decode] dynamic data back to [ReactionInScopeEnum].
class ReactionInScopeEnumTypeTransformer {
  factory ReactionInScopeEnumTypeTransformer() => _instance ??= const ReactionInScopeEnumTypeTransformer._();

  const ReactionInScopeEnumTypeTransformer._();

  String encode(ReactionInScopeEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionInScopeEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionInScopeEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'sign': return ReactionInScopeEnum.sign;
        case r'profile': return ReactionInScopeEnum.profile;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionInScopeEnumTypeTransformer] instance.
  static ReactionInScopeEnumTypeTransformer? _instance;
}



class ReactionInPeriodEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionInPeriodEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const daily = ReactionInPeriodEnum._(r'daily');
  static const weekly = ReactionInPeriodEnum._(r'weekly');
  static const monthly = ReactionInPeriodEnum._(r'monthly');
  static const quarterly = ReactionInPeriodEnum._(r'quarterly');
  static const yearly = ReactionInPeriodEnum._(r'yearly');

  /// List of all possible values in this [enum][ReactionInPeriodEnum].
  static const values = <ReactionInPeriodEnum>[
    daily,
    weekly,
    monthly,
    quarterly,
    yearly,
  ];

  static ReactionInPeriodEnum? fromJson(dynamic value) => ReactionInPeriodEnumTypeTransformer().decode(value);

  static List<ReactionInPeriodEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionInPeriodEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionInPeriodEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionInPeriodEnum] to String,
/// and [decode] dynamic data back to [ReactionInPeriodEnum].
class ReactionInPeriodEnumTypeTransformer {
  factory ReactionInPeriodEnumTypeTransformer() => _instance ??= const ReactionInPeriodEnumTypeTransformer._();

  const ReactionInPeriodEnumTypeTransformer._();

  String encode(ReactionInPeriodEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionInPeriodEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionInPeriodEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'daily': return ReactionInPeriodEnum.daily;
        case r'weekly': return ReactionInPeriodEnum.weekly;
        case r'monthly': return ReactionInPeriodEnum.monthly;
        case r'quarterly': return ReactionInPeriodEnum.quarterly;
        case r'yearly': return ReactionInPeriodEnum.yearly;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionInPeriodEnumTypeTransformer] instance.
  static ReactionInPeriodEnumTypeTransformer? _instance;
}



class ReactionInReactionEnum {
  /// Instantiate a new enum with the provided [value].
  const ReactionInReactionEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const up = ReactionInReactionEnum._(r'up');
  static const down = ReactionInReactionEnum._(r'down');

  /// List of all possible values in this [enum][ReactionInReactionEnum].
  static const values = <ReactionInReactionEnum>[
    up,
    down,
  ];

  static ReactionInReactionEnum? fromJson(dynamic value) => ReactionInReactionEnumTypeTransformer().decode(value);

  static List<ReactionInReactionEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <ReactionInReactionEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = ReactionInReactionEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [ReactionInReactionEnum] to String,
/// and [decode] dynamic data back to [ReactionInReactionEnum].
class ReactionInReactionEnumTypeTransformer {
  factory ReactionInReactionEnumTypeTransformer() => _instance ??= const ReactionInReactionEnumTypeTransformer._();

  const ReactionInReactionEnumTypeTransformer._();

  String encode(ReactionInReactionEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a ReactionInReactionEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  ReactionInReactionEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'up': return ReactionInReactionEnum.up;
        case r'down': return ReactionInReactionEnum.down;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [ReactionInReactionEnumTypeTransformer] instance.
  static ReactionInReactionEnumTypeTransformer? _instance;
}


