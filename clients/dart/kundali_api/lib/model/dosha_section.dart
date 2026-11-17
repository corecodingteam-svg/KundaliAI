//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class DoshaSection {
  /// Returns a new [DoshaSection] instance.
  DoshaSection({
    required this.group,
    required this.name,
    required this.status,
    required this.statusText,
    this.details = const [],
    this.rules = const [],
    this.note,
    this.remedies = const [],
  });

  String group;

  String name;

  DoshaSectionStatusEnum status;

  String statusText;

  /// Facts specific to this dosha (e.g. Mars per reference)
  List<String> details;

  List<ReportRule> rules;

  String? note;

  List<String> remedies;

  @override
  bool operator ==(Object other) => identical(this, other) || other is DoshaSection &&
    other.group == group &&
    other.name == name &&
    other.status == status &&
    other.statusText == statusText &&
    _deepEquality.equals(other.details, details) &&
    _deepEquality.equals(other.rules, rules) &&
    other.note == note &&
    _deepEquality.equals(other.remedies, remedies);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (group.hashCode) +
    (name.hashCode) +
    (status.hashCode) +
    (statusText.hashCode) +
    (details.hashCode) +
    (rules.hashCode) +
    (note == null ? 0 : note!.hashCode) +
    (remedies.hashCode);

  @override
  String toString() => 'DoshaSection[group=$group, name=$name, status=$status, statusText=$statusText, details=$details, rules=$rules, note=$note, remedies=$remedies]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'group'] = this.group;
      json[r'name'] = this.name;
      json[r'status'] = this.status;
      json[r'status_text'] = this.statusText;
      json[r'details'] = this.details;
      json[r'rules'] = this.rules;
    if (this.note != null) {
      json[r'note'] = this.note;
    } else {
      json[r'note'] = null;
    }
      json[r'remedies'] = this.remedies;
    return json;
  }

  /// Returns a new [DoshaSection] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static DoshaSection? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "DoshaSection[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "DoshaSection[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return DoshaSection(
        group: mapValueOfType<String>(json, r'group')!,
        name: mapValueOfType<String>(json, r'name')!,
        status: DoshaSectionStatusEnum.fromJson(json[r'status'])!,
        statusText: mapValueOfType<String>(json, r'status_text')!,
        details: json[r'details'] is Iterable
            ? (json[r'details'] as Iterable).cast<String>().toList(growable: false)
            : const [],
        rules: ReportRule.listFromJson(json[r'rules']),
        note: mapValueOfType<String>(json, r'note'),
        remedies: json[r'remedies'] is Iterable
            ? (json[r'remedies'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<DoshaSection> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DoshaSection>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DoshaSection.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, DoshaSection> mapFromJson(dynamic json) {
    final map = <String, DoshaSection>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = DoshaSection.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of DoshaSection-objects as value to a dart map
  static Map<String, List<DoshaSection>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<DoshaSection>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = DoshaSection.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'group',
    'name',
    'status',
    'status_text',
    'details',
    'rules',
    'remedies',
  };
}


class DoshaSectionStatusEnum {
  /// Instantiate a new enum with the provided [value].
  const DoshaSectionStatusEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const present = DoshaSectionStatusEnum._(r'present');
  static const mild = DoshaSectionStatusEnum._(r'mild');
  static const cancelled = DoshaSectionStatusEnum._(r'cancelled');
  static const absent = DoshaSectionStatusEnum._(r'absent');

  /// List of all possible values in this [enum][DoshaSectionStatusEnum].
  static const values = <DoshaSectionStatusEnum>[
    present,
    mild,
    cancelled,
    absent,
  ];

  static DoshaSectionStatusEnum? fromJson(dynamic value) => DoshaSectionStatusEnumTypeTransformer().decode(value);

  static List<DoshaSectionStatusEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <DoshaSectionStatusEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = DoshaSectionStatusEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [DoshaSectionStatusEnum] to String,
/// and [decode] dynamic data back to [DoshaSectionStatusEnum].
class DoshaSectionStatusEnumTypeTransformer {
  factory DoshaSectionStatusEnumTypeTransformer() => _instance ??= const DoshaSectionStatusEnumTypeTransformer._();

  const DoshaSectionStatusEnumTypeTransformer._();

  String encode(DoshaSectionStatusEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a DoshaSectionStatusEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  DoshaSectionStatusEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'present': return DoshaSectionStatusEnum.present;
        case r'mild': return DoshaSectionStatusEnum.mild;
        case r'cancelled': return DoshaSectionStatusEnum.cancelled;
        case r'absent': return DoshaSectionStatusEnum.absent;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [DoshaSectionStatusEnumTypeTransformer] instance.
  static DoshaSectionStatusEnumTypeTransformer? _instance;
}


