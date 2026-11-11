//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LifeEventIn {
  /// Returns a new [LifeEventIn] instance.
  LifeEventIn({
    required this.type,
    required this.date,
    this.datePrecision,
    this.note,
  });

  EventType type;

  DateTime date;

  LifeEventInDatePrecisionEnum? datePrecision;

  /// Encrypted at rest
  String? note;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LifeEventIn &&
    other.type == type &&
    other.date == date &&
    other.datePrecision == datePrecision &&
    other.note == note;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (type.hashCode) +
    (date.hashCode) +
    (datePrecision == null ? 0 : datePrecision!.hashCode) +
    (note == null ? 0 : note!.hashCode);

  @override
  String toString() => 'LifeEventIn[type=$type, date=$date, datePrecision=$datePrecision, note=$note]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'type'] = this.type;
      json[r'date'] = _dateFormatter.format(this.date.toUtc());
    if (this.datePrecision != null) {
      json[r'date_precision'] = this.datePrecision;
    } else {
      json[r'date_precision'] = null;
    }
    if (this.note != null) {
      json[r'note'] = this.note;
    } else {
      json[r'note'] = null;
    }
    return json;
  }

  /// Returns a new [LifeEventIn] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LifeEventIn? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LifeEventIn[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LifeEventIn[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LifeEventIn(
        type: EventType.fromJson(json[r'type'])!,
        date: mapDateTime(json, r'date', r'')!,
        datePrecision: LifeEventInDatePrecisionEnum.fromJson(json[r'date_precision']),
        note: mapValueOfType<String>(json, r'note'),
      );
    }
    return null;
  }

  static List<LifeEventIn> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LifeEventIn>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LifeEventIn.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LifeEventIn> mapFromJson(dynamic json) {
    final map = <String, LifeEventIn>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LifeEventIn.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LifeEventIn-objects as value to a dart map
  static Map<String, List<LifeEventIn>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LifeEventIn>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LifeEventIn.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'type',
    'date',
  };
}


class LifeEventInDatePrecisionEnum {
  /// Instantiate a new enum with the provided [value].
  const LifeEventInDatePrecisionEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const day = LifeEventInDatePrecisionEnum._(r'day');
  static const month = LifeEventInDatePrecisionEnum._(r'month');
  static const year = LifeEventInDatePrecisionEnum._(r'year');

  /// List of all possible values in this [enum][LifeEventInDatePrecisionEnum].
  static const values = <LifeEventInDatePrecisionEnum>[
    day,
    month,
    year,
  ];

  static LifeEventInDatePrecisionEnum? fromJson(dynamic value) => LifeEventInDatePrecisionEnumTypeTransformer().decode(value);

  static List<LifeEventInDatePrecisionEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LifeEventInDatePrecisionEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LifeEventInDatePrecisionEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [LifeEventInDatePrecisionEnum] to String,
/// and [decode] dynamic data back to [LifeEventInDatePrecisionEnum].
class LifeEventInDatePrecisionEnumTypeTransformer {
  factory LifeEventInDatePrecisionEnumTypeTransformer() => _instance ??= const LifeEventInDatePrecisionEnumTypeTransformer._();

  const LifeEventInDatePrecisionEnumTypeTransformer._();

  String encode(LifeEventInDatePrecisionEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a LifeEventInDatePrecisionEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  LifeEventInDatePrecisionEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'day': return LifeEventInDatePrecisionEnum.day;
        case r'month': return LifeEventInDatePrecisionEnum.month;
        case r'year': return LifeEventInDatePrecisionEnum.year;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [LifeEventInDatePrecisionEnumTypeTransformer] instance.
  static LifeEventInDatePrecisionEnumTypeTransformer? _instance;
}


