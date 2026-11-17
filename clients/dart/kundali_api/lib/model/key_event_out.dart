//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class KeyEventOut {
  /// Returns a new [KeyEventOut] instance.
  KeyEventOut({
    required this.kind,
    required this.title,
    required this.text,
    required this.start,
    required this.end,
    required this.age,
    required this.intensity,
    required this.past,
  });

  String kind;

  String title;

  String text;

  DateTime start;

  DateTime? end;

  num age;

  KeyEventOutIntensityEnum intensity;

  bool past;

  @override
  bool operator ==(Object other) => identical(this, other) || other is KeyEventOut &&
    other.kind == kind &&
    other.title == title &&
    other.text == text &&
    other.start == start &&
    other.end == end &&
    other.age == age &&
    other.intensity == intensity &&
    other.past == past;

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (kind.hashCode) +
    (title.hashCode) +
    (text.hashCode) +
    (start.hashCode) +
    (end == null ? 0 : end!.hashCode) +
    (age.hashCode) +
    (intensity.hashCode) +
    (past.hashCode);

  @override
  String toString() => 'KeyEventOut[kind=$kind, title=$title, text=$text, start=$start, end=$end, age=$age, intensity=$intensity, past=$past]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'kind'] = this.kind;
      json[r'title'] = this.title;
      json[r'text'] = this.text;
      json[r'start'] = _dateFormatter.format(this.start.toUtc());
    if (this.end != null) {
      json[r'end'] = _dateFormatter.format(this.end!.toUtc());
    } else {
      json[r'end'] = null;
    }
      json[r'age'] = this.age;
      json[r'intensity'] = this.intensity;
      json[r'past'] = this.past;
    return json;
  }

  /// Returns a new [KeyEventOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static KeyEventOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "KeyEventOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "KeyEventOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return KeyEventOut(
        kind: mapValueOfType<String>(json, r'kind')!,
        title: mapValueOfType<String>(json, r'title')!,
        text: mapValueOfType<String>(json, r'text')!,
        start: mapDateTime(json, r'start', r'')!,
        end: mapDateTime(json, r'end', r''),
        age: num.parse('${json[r'age']}'),
        intensity: KeyEventOutIntensityEnum.fromJson(json[r'intensity'])!,
        past: mapValueOfType<bool>(json, r'past')!,
      );
    }
    return null;
  }

  static List<KeyEventOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KeyEventOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KeyEventOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, KeyEventOut> mapFromJson(dynamic json) {
    final map = <String, KeyEventOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = KeyEventOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of KeyEventOut-objects as value to a dart map
  static Map<String, List<KeyEventOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<KeyEventOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = KeyEventOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'kind',
    'title',
    'text',
    'start',
    'end',
    'age',
    'intensity',
    'past',
  };
}


class KeyEventOutIntensityEnum {
  /// Instantiate a new enum with the provided [value].
  const KeyEventOutIntensityEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const major = KeyEventOutIntensityEnum._(r'major');
  static const moderate = KeyEventOutIntensityEnum._(r'moderate');
  static const minor = KeyEventOutIntensityEnum._(r'minor');

  /// List of all possible values in this [enum][KeyEventOutIntensityEnum].
  static const values = <KeyEventOutIntensityEnum>[
    major,
    moderate,
    minor,
  ];

  static KeyEventOutIntensityEnum? fromJson(dynamic value) => KeyEventOutIntensityEnumTypeTransformer().decode(value);

  static List<KeyEventOutIntensityEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KeyEventOutIntensityEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KeyEventOutIntensityEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [KeyEventOutIntensityEnum] to String,
/// and [decode] dynamic data back to [KeyEventOutIntensityEnum].
class KeyEventOutIntensityEnumTypeTransformer {
  factory KeyEventOutIntensityEnumTypeTransformer() => _instance ??= const KeyEventOutIntensityEnumTypeTransformer._();

  const KeyEventOutIntensityEnumTypeTransformer._();

  String encode(KeyEventOutIntensityEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a KeyEventOutIntensityEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  KeyEventOutIntensityEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'major': return KeyEventOutIntensityEnum.major;
        case r'moderate': return KeyEventOutIntensityEnum.moderate;
        case r'minor': return KeyEventOutIntensityEnum.minor;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [KeyEventOutIntensityEnumTypeTransformer] instance.
  static KeyEventOutIntensityEnumTypeTransformer? _instance;
}


