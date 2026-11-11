//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class LifeEvent {
  /// Returns a new [LifeEvent] instance.
  LifeEvent({
    required this.type,
    required this.date,
    this.datePrecision,
    this.note,
    required this.id,
    required this.profileId,
    this.source_,
    required this.verified,
    required this.createdAt,
  });

  EventType type;

  DateTime date;

  LifeEventDatePrecisionEnum? datePrecision;

  /// Encrypted at rest
  String? note;

  String id;

  String profileId;

  ///
  /// Please note: This property should have been non-nullable! Since the specification file
  /// does not include a default value (using the "default:" property), however, the generated
  /// source code must fall back to having a nullable type.
  /// Consider adding a "default:" property in the specification file to hide this note.
  ///
  EventSource? source_;

  /// Set by reviewers, not by the user
  bool verified;

  DateTime createdAt;

  @override
  bool operator ==(Object other) => identical(this, other) || other is LifeEvent &&
    other.type == type &&
    other.date == date &&
    other.datePrecision == datePrecision &&
    other.note == note &&
    other.id == id &&
    other.profileId == profileId &&
    other.source_ == source_ &&
    other.verified == verified &&
    other.createdAt == createdAt;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (type.hashCode) +
    (date.hashCode) +
    (datePrecision == null ? 0 : datePrecision!.hashCode) +
    (note == null ? 0 : note!.hashCode) +
    (id.hashCode) +
    (profileId.hashCode) +
    (source_ == null ? 0 : source_!.hashCode) +
    (verified.hashCode) +
    (createdAt.hashCode);

  @override
  String toString() => 'LifeEvent[type=$type, date=$date, datePrecision=$datePrecision, note=$note, id=$id, profileId=$profileId, source_=$source_, verified=$verified, createdAt=$createdAt]';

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
      json[r'id'] = this.id;
      json[r'profile_id'] = this.profileId;
    if (this.source_ != null) {
      json[r'source'] = this.source_;
    } else {
      json[r'source'] = null;
    }
      json[r'verified'] = this.verified;
      json[r'created_at'] = this.createdAt.toUtc().toIso8601String();
    return json;
  }

  /// Returns a new [LifeEvent] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static LifeEvent? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "LifeEvent[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "LifeEvent[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return LifeEvent(
        type: EventType.fromJson(json[r'type'])!,
        date: mapDateTime(json, r'date', r'')!,
        datePrecision: LifeEventDatePrecisionEnum.fromJson(json[r'date_precision']),
        note: mapValueOfType<String>(json, r'note'),
        id: mapValueOfType<String>(json, r'id')!,
        profileId: mapValueOfType<String>(json, r'profile_id')!,
        source_: EventSource.fromJson(json[r'source']),
        verified: mapValueOfType<bool>(json, r'verified')!,
        createdAt: mapDateTime(json, r'created_at', r'')!,
      );
    }
    return null;
  }

  static List<LifeEvent> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LifeEvent>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LifeEvent.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, LifeEvent> mapFromJson(dynamic json) {
    final map = <String, LifeEvent>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = LifeEvent.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of LifeEvent-objects as value to a dart map
  static Map<String, List<LifeEvent>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<LifeEvent>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = LifeEvent.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'type',
    'date',
    'id',
    'profile_id',
    'verified',
    'created_at',
  };
}


class LifeEventDatePrecisionEnum {
  /// Instantiate a new enum with the provided [value].
  const LifeEventDatePrecisionEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const day = LifeEventDatePrecisionEnum._(r'day');
  static const month = LifeEventDatePrecisionEnum._(r'month');
  static const year = LifeEventDatePrecisionEnum._(r'year');

  /// List of all possible values in this [enum][LifeEventDatePrecisionEnum].
  static const values = <LifeEventDatePrecisionEnum>[
    day,
    month,
    year,
  ];

  static LifeEventDatePrecisionEnum? fromJson(dynamic value) => LifeEventDatePrecisionEnumTypeTransformer().decode(value);

  static List<LifeEventDatePrecisionEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <LifeEventDatePrecisionEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = LifeEventDatePrecisionEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [LifeEventDatePrecisionEnum] to String,
/// and [decode] dynamic data back to [LifeEventDatePrecisionEnum].
class LifeEventDatePrecisionEnumTypeTransformer {
  factory LifeEventDatePrecisionEnumTypeTransformer() => _instance ??= const LifeEventDatePrecisionEnumTypeTransformer._();

  const LifeEventDatePrecisionEnumTypeTransformer._();

  String encode(LifeEventDatePrecisionEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a LifeEventDatePrecisionEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  LifeEventDatePrecisionEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'day': return LifeEventDatePrecisionEnum.day;
        case r'month': return LifeEventDatePrecisionEnum.month;
        case r'year': return LifeEventDatePrecisionEnum.year;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [LifeEventDatePrecisionEnumTypeTransformer] instance.
  static LifeEventDatePrecisionEnumTypeTransformer? _instance;
}


