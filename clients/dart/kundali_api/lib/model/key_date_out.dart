//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class KeyDateOut {
  /// Returns a new [KeyDateOut] instance.
  KeyDateOut({
    required this.date,
    required this.kind,
    this.area,
    required this.text,
    this.reasons = const [],
  });

  DateTime date;

  KeyDateOutKindEnum kind;

  String? area;

  String text;

  List<String> reasons;

  @override
  bool operator ==(Object other) => identical(this, other) || other is KeyDateOut &&
    other.date == date &&
    other.kind == kind &&
    other.area == area &&
    other.text == text &&
    _deepEquality.equals(other.reasons, reasons);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (date.hashCode) +
    (kind.hashCode) +
    (area == null ? 0 : area!.hashCode) +
    (text.hashCode) +
    (reasons.hashCode);

  @override
  String toString() => 'KeyDateOut[date=$date, kind=$kind, area=$area, text=$text, reasons=$reasons]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'date'] = _dateFormatter.format(this.date.toUtc());
      json[r'kind'] = this.kind;
    if (this.area != null) {
      json[r'area'] = this.area;
    } else {
      json[r'area'] = null;
    }
      json[r'text'] = this.text;
      json[r'reasons'] = this.reasons;
    return json;
  }

  /// Returns a new [KeyDateOut] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static KeyDateOut? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "KeyDateOut[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "KeyDateOut[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return KeyDateOut(
        date: mapDateTime(json, r'date', r'')!,
        kind: KeyDateOutKindEnum.fromJson(json[r'kind'])!,
        area: mapValueOfType<String>(json, r'area'),
        text: mapValueOfType<String>(json, r'text')!,
        reasons: json[r'reasons'] is Iterable
            ? (json[r'reasons'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<KeyDateOut> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KeyDateOut>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KeyDateOut.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, KeyDateOut> mapFromJson(dynamic json) {
    final map = <String, KeyDateOut>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = KeyDateOut.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of KeyDateOut-objects as value to a dart map
  static Map<String, List<KeyDateOut>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<KeyDateOut>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = KeyDateOut.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'date',
    'kind',
    'text',
  };
}


class KeyDateOutKindEnum {
  /// Instantiate a new enum with the provided [value].
  const KeyDateOutKindEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const best = KeyDateOutKindEnum._(r'best');
  static const challenging = KeyDateOutKindEnum._(r'challenging');
  static const event = KeyDateOutKindEnum._(r'event');

  /// List of all possible values in this [enum][KeyDateOutKindEnum].
  static const values = <KeyDateOutKindEnum>[
    best,
    challenging,
    event,
  ];

  static KeyDateOutKindEnum? fromJson(dynamic value) => KeyDateOutKindEnumTypeTransformer().decode(value);

  static List<KeyDateOutKindEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KeyDateOutKindEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KeyDateOutKindEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [KeyDateOutKindEnum] to String,
/// and [decode] dynamic data back to [KeyDateOutKindEnum].
class KeyDateOutKindEnumTypeTransformer {
  factory KeyDateOutKindEnumTypeTransformer() => _instance ??= const KeyDateOutKindEnumTypeTransformer._();

  const KeyDateOutKindEnumTypeTransformer._();

  String encode(KeyDateOutKindEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a KeyDateOutKindEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  KeyDateOutKindEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'best': return KeyDateOutKindEnum.best;
        case r'challenging': return KeyDateOutKindEnum.challenging;
        case r'event': return KeyDateOutKindEnum.event;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [KeyDateOutKindEnumTypeTransformer] instance.
  static KeyDateOutKindEnumTypeTransformer? _instance;
}


