//
// AUTO-GENERATED FILE, DO NOT MODIFY!
//
// @dart=2.18

// ignore_for_file: unused_element, unused_import
// ignore_for_file: always_put_required_named_parameters_first
// ignore_for_file: constant_identifier_names
// ignore_for_file: lines_longer_than_80_chars

part of openapi.api;

class KootaResult {
  /// Returns a new [KootaResult] instance.
  KootaResult({
    required this.koota,
    required this.points,
    required this.rawScore,
    required this.scoreAfterCancellation,
    required this.maxPoints,
    required this.explanationKey,
    this.params = const {},
    this.dosha = false,
    this.cancelled = false,
    this.cancellationKeys = const [],
  });

  KootaResultKootaEnum koota;

  /// Displayed score (raw or after cancellation, per settings)
  num points;

  /// Score before any dosha cancellation
  num rawScore;

  /// Full points if the dosha is cancelled
  num scoreAfterCancellation;

  num maxPoints;

  /// i18n key, e.g. matching.nadi.same
  String explanationKey;

  /// Values for the i18n message (keys, not text)
  Map<String, String> params;

  bool dosha;

  bool cancelled;

  List<String> cancellationKeys;

  @override
  bool operator ==(Object other) => identical(this, other) || other is KootaResult &&
    other.koota == koota &&
    other.points == points &&
    other.rawScore == rawScore &&
    other.scoreAfterCancellation == scoreAfterCancellation &&
    other.maxPoints == maxPoints &&
    other.explanationKey == explanationKey &&
    _deepEquality.equals(other.params, params) &&
    other.dosha == dosha &&
    other.cancelled == cancelled &&
    _deepEquality.equals(other.cancellationKeys, cancellationKeys);

  @override
  int get hashCode =>
    // ignore: unnecessary_parenthesis
    (koota.hashCode) +
    (points.hashCode) +
    (rawScore.hashCode) +
    (scoreAfterCancellation.hashCode) +
    (maxPoints.hashCode) +
    (explanationKey.hashCode) +
    (params.hashCode) +
    (dosha.hashCode) +
    (cancelled.hashCode) +
    (cancellationKeys.hashCode);

  @override
  String toString() => 'KootaResult[koota=$koota, points=$points, rawScore=$rawScore, scoreAfterCancellation=$scoreAfterCancellation, maxPoints=$maxPoints, explanationKey=$explanationKey, params=$params, dosha=$dosha, cancelled=$cancelled, cancellationKeys=$cancellationKeys]';

  Map<String, dynamic> toJson() {
    final json = <String, dynamic>{};
      json[r'koota'] = this.koota;
      json[r'points'] = this.points;
      json[r'raw_score'] = this.rawScore;
      json[r'score_after_cancellation'] = this.scoreAfterCancellation;
      json[r'max_points'] = this.maxPoints;
      json[r'explanation_key'] = this.explanationKey;
      json[r'params'] = this.params;
      json[r'dosha'] = this.dosha;
      json[r'cancelled'] = this.cancelled;
      json[r'cancellation_keys'] = this.cancellationKeys;
    return json;
  }

  /// Returns a new [KootaResult] instance and imports its values from
  /// [value] if it's a [Map], null otherwise.
  // ignore: prefer_constructors_over_static_methods
  static KootaResult? fromJson(dynamic value) {
    if (value is Map) {
      final json = value.cast<String, dynamic>();

      // Ensure that the map contains the required keys.
      // Note 1: the values aren't checked for validity beyond being non-null.
      // Note 2: this code is stripped in release mode!
      assert(() {
        requiredKeys.forEach((key) {
          assert(json.containsKey(key), 'Required key "KootaResult[$key]" is missing from JSON.');
          assert(json[key] != null, 'Required key "KootaResult[$key]" has a null value in JSON.');
        });
        return true;
      }());

      return KootaResult(
        koota: KootaResultKootaEnum.fromJson(json[r'koota'])!,
        points: num.parse('${json[r'points']}'),
        rawScore: num.parse('${json[r'raw_score']}'),
        scoreAfterCancellation: num.parse('${json[r'score_after_cancellation']}'),
        maxPoints: num.parse('${json[r'max_points']}'),
        explanationKey: mapValueOfType<String>(json, r'explanation_key')!,
        params: mapCastOfType<String, String>(json, r'params')!,
        dosha: mapValueOfType<bool>(json, r'dosha') ?? false,
        cancelled: mapValueOfType<bool>(json, r'cancelled') ?? false,
        cancellationKeys: json[r'cancellation_keys'] is Iterable
            ? (json[r'cancellation_keys'] as Iterable).cast<String>().toList(growable: false)
            : const [],
      );
    }
    return null;
  }

  static List<KootaResult> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KootaResult>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KootaResult.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }

  static Map<String, KootaResult> mapFromJson(dynamic json) {
    final map = <String, KootaResult>{};
    if (json is Map && json.isNotEmpty) {
      json = json.cast<String, dynamic>(); // ignore: parameter_assignments
      for (final entry in json.entries) {
        final value = KootaResult.fromJson(entry.value);
        if (value != null) {
          map[entry.key] = value;
        }
      }
    }
    return map;
  }

  // maps a json object with a list of KootaResult-objects as value to a dart map
  static Map<String, List<KootaResult>> mapListFromJson(dynamic json, {bool growable = false,}) {
    final map = <String, List<KootaResult>>{};
    if (json is Map && json.isNotEmpty) {
      // ignore: parameter_assignments
      json = json.cast<String, dynamic>();
      for (final entry in json.entries) {
        map[entry.key] = KootaResult.listFromJson(entry.value, growable: growable,);
      }
    }
    return map;
  }

  /// The list of required keys that must be present in a JSON.
  static const requiredKeys = <String>{
    'koota',
    'points',
    'raw_score',
    'score_after_cancellation',
    'max_points',
    'explanation_key',
    'params',
  };
}


class KootaResultKootaEnum {
  /// Instantiate a new enum with the provided [value].
  const KootaResultKootaEnum._(this.value);

  /// The underlying value of this enum member.
  final String value;

  @override
  String toString() => value;

  String toJson() => value;

  static const varna = KootaResultKootaEnum._(r'varna');
  static const vashya = KootaResultKootaEnum._(r'vashya');
  static const tara = KootaResultKootaEnum._(r'tara');
  static const yoni = KootaResultKootaEnum._(r'yoni');
  static const grahaMaitri = KootaResultKootaEnum._(r'graha_maitri');
  static const gana = KootaResultKootaEnum._(r'gana');
  static const bhakoot = KootaResultKootaEnum._(r'bhakoot');
  static const nadi = KootaResultKootaEnum._(r'nadi');

  /// List of all possible values in this [enum][KootaResultKootaEnum].
  static const values = <KootaResultKootaEnum>[
    varna,
    vashya,
    tara,
    yoni,
    grahaMaitri,
    gana,
    bhakoot,
    nadi,
  ];

  static KootaResultKootaEnum? fromJson(dynamic value) => KootaResultKootaEnumTypeTransformer().decode(value);

  static List<KootaResultKootaEnum> listFromJson(dynamic json, {bool growable = false,}) {
    final result = <KootaResultKootaEnum>[];
    if (json is List && json.isNotEmpty) {
      for (final row in json) {
        final value = KootaResultKootaEnum.fromJson(row);
        if (value != null) {
          result.add(value);
        }
      }
    }
    return result.toList(growable: growable);
  }
}

/// Transformation class that can [encode] an instance of [KootaResultKootaEnum] to String,
/// and [decode] dynamic data back to [KootaResultKootaEnum].
class KootaResultKootaEnumTypeTransformer {
  factory KootaResultKootaEnumTypeTransformer() => _instance ??= const KootaResultKootaEnumTypeTransformer._();

  const KootaResultKootaEnumTypeTransformer._();

  String encode(KootaResultKootaEnum data) => data.value;

  /// Decodes a [dynamic value][data] to a KootaResultKootaEnum.
  ///
  /// If [allowNull] is true and the [dynamic value][data] cannot be decoded successfully,
  /// then null is returned. However, if [allowNull] is false and the [dynamic value][data]
  /// cannot be decoded successfully, then an [UnimplementedError] is thrown.
  ///
  /// The [allowNull] is very handy when an API changes and a new enum value is added or removed,
  /// and users are still using an old app with the old code.
  KootaResultKootaEnum? decode(dynamic data, {bool allowNull = true}) {
    if (data != null) {
      switch (data) {
        case r'varna': return KootaResultKootaEnum.varna;
        case r'vashya': return KootaResultKootaEnum.vashya;
        case r'tara': return KootaResultKootaEnum.tara;
        case r'yoni': return KootaResultKootaEnum.yoni;
        case r'graha_maitri': return KootaResultKootaEnum.grahaMaitri;
        case r'gana': return KootaResultKootaEnum.gana;
        case r'bhakoot': return KootaResultKootaEnum.bhakoot;
        case r'nadi': return KootaResultKootaEnum.nadi;
        default:
          if (!allowNull) {
            throw ArgumentError('Unknown enum value to decode: $data');
          }
      }
    }
    return null;
  }

  /// Singleton [KootaResultKootaEnumTypeTransformer] instance.
  static KootaResultKootaEnumTypeTransformer? _instance;
}


